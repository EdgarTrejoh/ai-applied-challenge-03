from __future__ import annotations

import os
import json
from typing import Dict, Any, Tuple
from openai import OpenAI

from decision_prompts import (
    build_prompt_exec_summary,
    build_prompt_scenarios,
    build_prompt_evaluation,
)


def _extract_pass_fail(evaluation_text: str) -> Tuple[bool, str]:
    # Simple, robust check
    upper = evaluation_text.upper()
    if "RESULTADO:" in upper and "PASS" in upper.split("RESULTADO:")[1][:20]:
        return True, evaluation_text
    return False, evaluation_text


def _chat(client: OpenAI, model: str, prompt: str) -> str:
    resp = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": "Eres un analista ejecutivo. Cumple estrictamente restricciones. No inventes datos."},
            {"role": "user", "content": prompt},
        ],
        temperature=0.2,
    )
    return resp.choices[0].message.content.strip()


def run_ai_decision_copilot(
    payload: Dict[str, Any],
    model: str = "gpt-4.1-mini",
    max_iterations: int = 2,
) -> Dict[str, Any]:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise EnvironmentError("Falta OPENAI_API_KEY en variables de entorno.")

    client = OpenAI(api_key=api_key)

    log: Dict[str, Any] = {
        "model": model,
        "iterations": [],
        "final": {},
    }

    # ---- A) Executive summary with evaluation + iteration
    prompt_a = build_prompt_exec_summary(payload)

    a_text = ""
    a_eval = ""
    a_pass = False
    corrections = ""

    for i in range(1, max_iterations + 1):
        if corrections:
            prompt_iter = prompt_a + "\n\nCORRECCIONES (OBLIGATORIAS):\n" + corrections
        else:
            prompt_iter = prompt_a

        a_text = _chat(client, model, prompt_iter)
        eval_prompt = build_prompt_evaluation(a_text)
        a_eval = _chat(client, model, eval_prompt)
        a_pass, _ = _extract_pass_fail(a_eval)

        step = {
            "step": "exec_summary",
            "iteration": i,
            "prompt": prompt_iter,
            "response": a_text,
            "evaluation_prompt": eval_prompt,
            "evaluation_response": a_eval,
            "pass": a_pass,
        }
        log["iterations"].append(step)

        if a_pass:
            break

        # pull corrections section (simple heuristic)
        if "CORRECCIONES:" in a_eval:
            corrections = a_eval.split("CORRECCIONES:", 1)[1].strip()
        else:
            corrections = "Reescribe cumpliendo las restricciones y formato solicitado."

    # ---- B) Scenarios with evaluation + iteration
    prompt_b = build_prompt_scenarios(payload)

    b_text = ""
    b_eval = ""
    b_pass = False
    corrections_b = ""

    for i in range(1, max_iterations + 1):
        if corrections_b:
            prompt_iter = prompt_b + "\n\nCORRECCIONES (OBLIGATORIAS):\n" + corrections_b
        else:
            prompt_iter = prompt_b

        b_text = _chat(client, model, prompt_iter)
        eval_prompt = build_prompt_evaluation(b_text)
        b_eval = _chat(client, model, eval_prompt)
        b_pass, _ = _extract_pass_fail(b_eval)

        step = {
            "step": "scenarios",
            "iteration": i,
            "prompt": prompt_iter,
            "response": b_text,
            "evaluation_prompt": eval_prompt,
            "evaluation_response": b_eval,
            "pass": b_pass,
        }
        log["iterations"].append(step)

        if b_pass:
            break

        if "CORRECCIONES:" in b_eval:
            corrections_b = b_eval.split("CORRECCIONES:", 1)[1].strip()
        else:
            corrections_b = "Reescribe cumpliendo las restricciones y formato solicitado."

    log["final"] = {
        "exec_summary": {"text": a_text, "pass": a_pass, "evaluation": a_eval},
        "scenarios": {"text": b_text, "pass": b_pass, "evaluation": b_eval},
    }

    # hard stop if fails persist (avoid infinite loops; enforce governance)
    if not a_pass or not b_pass:
        log["final"]["status"] = "FAIL"
    else:
        log["final"]["status"] = "PASS"

    return log