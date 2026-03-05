from __future__ import annotations
from typing import Dict, Any


def build_prompt_exec_summary(payload: Dict[str, Any]) -> str:
    v = payload["variables"]
    d_base = payload["decisions"]["base"]

    return f"""
TAREA:
Redacta un resumen ejecutivo para Comité sobre política de crecimiento de cartera hipotecaria.

CONTEXTO (datos):
- Ventana de análisis: {payload["window_months"]} meses
- Última fecha: {payload["latest_date"]}

Inflación YoY:
- Actual: {v["inflation"]["latest"]:.2f}%
- Promedio ventana: {v["inflation"]["avg"]:.2f}%
- Delta: {v["inflation"]["delta_pp"]:+.2f} pp

Tasa Banxico:
- Actual: {v["banxico_rate"]["latest"]:.2f}%
- Promedio ventana: {v["banxico_rate"]["avg"]:.2f}%
- Delta: {v["banxico_rate"]["delta_pp"]:+.2f} pp

SHF HPI YoY:
- Actual: {v["shf_hpi"]["latest"]:.2f}%
- Promedio ventana: {v["shf_hpi"]["avg"]:.2f}%
- Delta: {v["shf_hpi"]["delta_pp"]:+.2f} pp

Motor determinista:
- Semáforo (reglas): {d_base["status_rules"]}
- Score (0-100): {d_base["score"]:.0f}
- Semáforo (score): {d_base["status_score"]}
- ¿Revisión humana recomendada?: {d_base["needs_human_review"]}

REFERENCIAS:
Interpretación macro simple (inflación y tasa como presión financiera; SHF como señal sectorial de vivienda).

RESTRICCIONES:
- Usa exclusivamente los datos provistos.
- No introduzcas nuevas variables (PIB, empleo, tipo de cambio, etc.).
- Máximo 140 palabras.
- Incluye 1 recomendación clara (Expandir prudente / Expandir selectivo / Contener).
- Incluye 1 control concreto (ej. ajuste de pricing, límites de originación, monitoreo).
- Declara límites/supuestos.

FORMATO:
- 2–3 frases de diagnóstico
- 1 frase de recomendación
- 1 bullet de control
- 1 línea de “supuestos y límites”
""".strip()


def build_prompt_scenarios(payload: Dict[str, Any]) -> str:
    base = payload["decisions"]["base"]
    stress = payload["decisions"]["stress"]
    relief = payload["decisions"]["relief"]

    return f"""
TAREA:
Para cada escenario (Base, Estrés, Alivio), redacta una recomendación breve (máx 70 palabras por escenario) para política de crecimiento hipotecario.

CONTEXTO:
Escenario Base:
- Semáforo reglas: {base["status_rules"]}
- Score: {base["score"]:.0f}

Escenario Estrés (shocks en pp):
- Inflación: {stress["shocks_pp"]["inflation"]:+.2f}
- Tasa: {stress["shocks_pp"]["rate"]:+.2f}
- SHF: {stress["shocks_pp"]["shf"]:+.2f}
- Semáforo reglas: {stress["status_rules"]}
- Score: {stress["score"]:.0f}

Escenario Alivio (shocks en pp):
- Inflación: {relief["shocks_pp"]["inflation"]:+.2f}
- Tasa: {relief["shocks_pp"]["rate"]:+.2f}
- SHF: {relief["shocks_pp"]["shf"]:+.2f}
- Semáforo reglas: {relief["status_rules"]}
- Score: {relief["score"]:.0f}

RESTRICCIONES:
- Usa solo los datos provistos.
- Propón 1 medida/mitigante por escenario.
- Evita lenguaje absoluto (“garantiza”, “seguro”).
- No agregues variables no dadas.

FORMATO:
Base: ...
Estrés: ...
Alivio: ...
""".strip()


def build_prompt_evaluation(text_to_eval: str) -> str:
    return f"""
Evalúa el texto siguiente con checklist:

1) ¿Usa solo datos provistos (sin nuevas variables)?
2) ¿Es coherente con semáforo/score reportado?
3) ¿Incluye recomendación y control concreto?
4) ¿Evita afirmaciones absolutas y no justificadas?
5) ¿Declara límites/supuestos?

Responde EXACTAMENTE con este formato:

RESULTADO: PASS o FAIL
HALLAZGOS:
- ...
CORRECCIONES:
- ... (solo si FAIL; si PASS, escribe "N/A")

TEXTO A EVALUAR:
\"\"\"
{text_to_eval}
\"\"\"
""".strip()