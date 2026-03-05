from __future__ import annotations

import os
import json
import pandas as pd
from dotenv import load_dotenv


from decision_engine import EngineConfig, compute_variable_stats, build_engine_payload
from decision_runner import run_ai_decision_copilot
from build_decision_packet import build_decision_packet_pdf

load_dotenv()

INPUT_CSV = "data/clean/macro_monthly.csv"
OUTPUT_JSON = "outputs/decision_log.json"
OUTPUT_PDF = "outputs/decision_packet.pdf"


def main():
    if not os.path.exists(INPUT_CSV):
        raise FileNotFoundError(f"No se encontró el dataset limpio en: {INPUT_CSV}")

    df = pd.read_csv(INPUT_CSV)
    required = {"date", "inflation_yoy", "banxico_rate", "shf_hpi_yoy"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Faltan columnas requeridas: {sorted(missing)}")

    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date")

    cfg = EngineConfig(window_months=24)

    # ventana
    df_w = df.tail(cfg.window_months).copy()
    if len(df_w) < 13:
        raise ValueError("Insuficientes datos mensuales. Recomendado >= 13 meses para baseline y YoY.")

    stats = {
        "inflation": compute_variable_stats(df_w["inflation_yoy"].astype(float).tolist()),
        "rate": compute_variable_stats(df_w["banxico_rate"].astype(float).tolist()),
        "shf": compute_variable_stats(df_w["shf_hpi_yoy"].astype(float).tolist()),
    }

    latest_date = df_w["date"].iloc[-1].date().isoformat()
    payload = build_engine_payload(stats=stats, cfg=cfg, date_latest=latest_date)

    # IA co-pilot + evaluation loop
    ai_log = run_ai_decision_copilot(payload, model="gpt-4.1-mini", max_iterations=2)

    # audit log
    os.makedirs("outputs", exist_ok=True)
    final_log = {
        "engine": payload,
        "ai": ai_log,
    }
    with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
        json.dump(final_log, f, ensure_ascii=False, indent=2)

    # if FAIL after iterations, still produce PDF but mark status
    pdf_path = build_decision_packet_pdf(payload, ai_log, output_path=OUTPUT_PDF)

    print("✅ Challenge #3 listo.")
    print(f"📄 PDF: {pdf_path}")
    print(f"🧾 LOG: {OUTPUT_JSON}")
    print(f"🤖 AI status: {ai_log['final']['status']}")


if __name__ == "__main__":
    main()