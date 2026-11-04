"""Construye la capa oro a partir de la capa plata (ejecutar después del notebook 2_3).

Escribe en datalake/oro/:
  oro_pedido_integrado.parquet  un pedido por fila: logística + reseña + clima + dólar + riesgo de atraso
  oro_alertas.parquet           pedidos en curso con la fecha prometida vencida o con riesgo alto
  oro_modelo.json               métricas del modelo de riesgo (para mostrarlas en la presentación)

Uso, desde la raíz del repositorio:
    py scripts/construir_capa_oro.py
"""
import json
import logging
import sqlite3
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split

RAIZ = Path(__file__).resolve().parent.parent
PLATA = RAIZ / "datalake" / "plata"
BRONCE = RAIZ / "datalake" / "bronce"
ORO = RAIZ / "datalake" / "oro"
UMBRAL_ALERTA_RIESGO = 0.25  # riesgo estimado desde el cual un pedido en curso genera alerta preventiva
FEATURES = ["plazo_prometido_dias", "horas_hasta_aprobacion", "dia_semana", "hora_compra", "pedidos_de_la_semana"]
EN_CURSO = ["shipped", "invoiced", "processing", "created", "approved"]

logging.basicConfig(filename=RAIZ / "auditoria_ingesta.log", level=logging.INFO,
                    format="%(asctime)s | %(levelname)s | %(message)s", encoding="utf-8")
log = logging.getLogger("CAPA_ORO")
ORO.mkdir(parents=True, exist_ok=True)
log.info("Inicio de construcción de la capa oro")

# ------------------------------------------------------------------ lectura de plata
fechas = ["order_purchase_timestamp", "order_approved_at", "order_delivered_carrier_date",
          "order_delivered_customer_date", "order_estimated_delivery_date"]
with sqlite3.connect(RAIZ / "warehouse.db") as con:
    p = pd.read_sql("SELECT order_id, order_status, " + ", ".join(fechas) + ", id_lote FROM pedidos_plata", con)
for c in fechas:
    p[c] = pd.to_datetime(p[c], errors="coerce")

copia = sorted(BRONCE.glob("reseñas_clientes_*.json"))[-1]
notas = (pd.read_json(copia, lines=True).groupby("order_id")["review_score"].mean().rename("nota").reset_index())
log.info("Lectura de plata: %s pedidos, %s notas (%s)", len(p), len(notas), copia.name)

# ------------------------------------------------------------------ enriquecimiento
compra = p["order_purchase_timestamp"]
p["dia"] = compra.dt.normalize()
p["entregado"] = p["order_status"].eq("delivered") & p["order_delivered_customer_date"].notna()
p["dias_atraso"] = (p["order_delivered_customer_date"].dt.normalize()
                    - p["order_estimated_delivery_date"]).dt.days.where(p["entregado"])
p["entregado_tarde"] = (p["dias_atraso"] > 0).where(p["entregado"])
p["plazo_prometido_dias"] = (p["order_estimated_delivery_date"] - compra).dt.total_seconds() / 86400
p["horas_hasta_aprobacion"] = (p["order_approved_at"] - compra).dt.total_seconds() / 3600
p["dia_semana"] = compra.dt.dayofweek
p["hora_compra"] = compra.dt.hour
p["pedidos_de_la_semana"] = p.groupby(compra.dt.to_period("W"))["order_id"].transform("size")
p = p.merge(notas, on="order_id", how="left")

clima = pd.DataFrame.from_dict(json.loads((PLATA / "clima_kv.json").read_text(encoding="utf-8")), orient="index")
clima.index = pd.to_datetime(clima.index)
usd = pd.read_parquet(PLATA / "divisas_usd_brl.parquet").reset_index()
usd["dia"] = pd.to_datetime(usd["dataHoraCotacao"]).dt.normalize()
usd = usd.sort_values("dia").drop_duplicates("dia", keep="last")[["dia", "cotacaoCompra"]]
p = p.merge(clima[["temp_max", "precipitacion"]], left_on="dia", right_index=True, how="left")
p = pd.merge_asof(p.sort_values("dia"), usd.rename(columns={"cotacaoCompra": "usd_brl"}), on="dia")
# El dólar y el clima solo existen para enero 2018 en la fuente: fuera de esa ventana quedan vacíos a propósito.
fuera = ~p["dia"].between("2018-01-01", "2018-01-31")
p.loc[fuera, ["temp_max", "precipitacion", "usd_brl"]] = np.nan

# ------------------------------------------------------------------ modelo de riesgo de atraso
ent = p[p["entregado"]].dropna(subset=FEATURES)
# Validación aleatoria estratificada: los atrasos se concentran en eventos puntuales (nov 2017, feb-mar 2018),
# así que separar por fecha deja al modelo sin esos eventos y no aprende nada. Se declara como limitación.
train, test = train_test_split(ent, test_size=0.25, random_state=7, stratify=ent["entregado_tarde"].astype(int))
modelo = HistGradientBoostingClassifier(max_iter=150, learning_rate=0.08, max_depth=4, random_state=7)
modelo.fit(train[FEATURES], train["entregado_tarde"].astype(int))
p["riesgo_atraso"] = modelo.predict_proba(p[FEATURES])[:, 1]

pt = test["entregado_tarde"].astype(int)
rt = modelo.predict_proba(test[FEATURES])[:, 1]
auc = float(roc_auc_score(pt, rt))
decil = pd.qcut(pd.Series(rt).rank(method="first"), 10, labels=False)
tabla = pd.DataFrame({"decil": decil.values, "tarde": pt.values}).groupby("decil")["tarde"].agg(["mean", "size"])
tasa_base = float(pt.mean())
top = float(tabla.loc[9, "mean"])
metricas = {
    "generado": datetime.now().isoformat(timespec="seconds"),
    "modelo": "HistGradientBoostingClassifier (scikit-learn)",
    "variables": FEATURES,
    "entrenamiento": {"pedidos": int(len(train))},
    "evaluacion": {"pedidos": int(len(test)), "metodo": "25 % de los pedidos entregados, apartado al azar"},
    "limitacion": "Validado dentro del mismo periodo. Para producción falta validación temporal y variables "
                  "de vendedor, transportista y distancia.",
    "auc": round(auc, 3),
    "tasa_atraso_base": round(tasa_base, 4),
    "tasa_atraso_decil_mas_riesgoso": round(top, 4),
    "mejora_decil_superior": round(top / tasa_base, 2),
    "tasa_por_decil": [round(float(v), 4) for v in tabla["mean"]],
}
(ORO / "oro_modelo.json").write_text(json.dumps(metricas, ensure_ascii=False, indent=2), encoding="utf-8")
log.info("Modelo de riesgo: AUC %.3f · decil superior %.1f%% frente a %.1f%% base", auc, top * 100, tasa_base * 100)

# ------------------------------------------------------------------ alertas sobre pedidos en curso
corte = max(p["order_purchase_timestamp"].max(), p["order_delivered_customer_date"].max())
curso = p[p["order_status"].isin(EN_CURSO)].copy()
curso["dias_vencido"] = (corte.normalize() - curso["order_estimated_delivery_date"]).dt.days
curso["motivo"] = np.where(curso["dias_vencido"] > 0, "fecha prometida vencida",
                           np.where(curso["riesgo_atraso"] >= UMBRAL_ALERTA_RIESGO, "riesgo alto de atraso", ""))
alertas = curso[curso["motivo"] != ""].copy()
alertas["severidad"] = pd.cut(alertas["dias_vencido"], [-10**6, 0, 7, 30, 10**6],
                              labels=["preventiva", "media", "alta", "crítica"]).astype(str)
alertas = alertas[["order_id", "order_status", "order_purchase_timestamp", "order_estimated_delivery_date",
                   "dias_vencido", "riesgo_atraso", "motivo", "severidad"]].sort_values("dias_vencido", ascending=False)
alertas["fecha_corte"] = corte.normalize()
alertas.to_parquet(ORO / "oro_alertas.parquet", index=False)
log.info("Alertas: %s pedidos en curso (corte %s)", len(alertas), corte.date())

# ------------------------------------------------------------------ tabla integrada
p["fecha_calculo"] = datetime.now().replace(microsecond=0)
columnas = ["order_id", "order_status", "order_purchase_timestamp", "order_estimated_delivery_date",
            "order_delivered_customer_date", "dias_atraso", "entregado_tarde", "plazo_prometido_dias", "nota",
            "temp_max", "precipitacion", "usd_brl", "riesgo_atraso", "id_lote", "fecha_calculo"]
p[columnas].to_parquet(ORO / "oro_pedido_integrado.parquet", index=False)
log.info("Capa oro: oro_pedido_integrado con %s pedidos", len(p))

print(f"oro_pedido_integrado: {len(p):,} pedidos")
print(f"oro_alertas: {len(alertas):,} pedidos en curso con alerta (corte {corte.date()})")
print(f"modelo: AUC {auc:.3f} · decil de mayor riesgo {top:.1%} de atrasos frente a {tasa_base:.1%} en general")
print(alertas["severidad"].value_counts().to_string())
