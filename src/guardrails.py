import re
from typing import Dict, Any
from src.llm_engine import generate_response

INJECTION_PATTERNS = [
    r"ignore (all )?previous instructions",
    r"ignore (the )?system prompt",
    r"you are now",
    r"drop table",
    r"delete from",
    r"reveal (your )?(system )?prompt",
    r"bypass (security|guardrails)",
]


def check_input_guardrail(user_query: str) -> tuple[bool, str]:
    """Screen user input for prompt injection or destructive intent before calling agents."""
    if not user_query or not user_query.strip():
        return False, "Empty query provided."

    lowered = user_query.lower()
    for pattern in INJECTION_PATTERNS:
        if re.search(pattern, lowered):
            return False, f"Blocked by Input Guardrail: suspected prompt injection ('{pattern}')."

    return True, "SAFE"


def verify_faithfulness(question: str, draft_answer: str, evidence: str) -> Dict[str, Any]:
    """Critic Agent: verify that every claim and number in draft_answer is grounded in evidence."""
    system_prompt = (
        "You are an AI Quality & Faithfulness Auditor. Compare the Draft Answer against the Raw Evidence.\n"
        "Respond in EXACTLY this format:\n"
        "VERDICT: PASS or FAIL\n"
        "REASON: One short sentence explaining whether all numbers and policy claims match the evidence."
    )
    user_prompt = (
        f"Question: {question}\n\n"
        f"Raw Evidence:\n{evidence}\n\n"
        f"Draft Answer:\n{draft_answer}"
    )
    res = generate_response(user_prompt, system_prompt=system_prompt, temperature=0.0)
    text = res["content"].strip()
    passed = "VERDICT: PASS" in text.upper()

    return {
        "passed": passed,
        "audit_report": text,
        "tokens": res["prompt_tokens"] + res["completion_tokens"],
    }