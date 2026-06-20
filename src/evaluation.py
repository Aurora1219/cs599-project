from typing import Dict, List


def evaluate_demo_output(plan: List[str], result: str, risks: List[str]) -> Dict[str, int]:
    completeness = min(100, len(plan) * 12 + (20 if result else 0))
    robustness = min(100, 40 + len(risks) * 12)
    actionability = 92 if len(plan) >= 5 else 65
    clarity = 88 if result and "密码" in "".join(risks) else 75
    return {
        "completeness": completeness,
        "clarity": clarity,
        "actionability": actionability,
        "robustness": robustness,
    }
