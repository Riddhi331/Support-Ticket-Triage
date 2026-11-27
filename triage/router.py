"""The safety policy: decide whether a ticket may be auto-handled."""
from dataclasses import dataclass, field

from . import config as C
from .classifiers import Result, RuleClassifier


@dataclass
class Decision:
    needs_review: bool
    reasons: list = field(default_factory=list)


def decide(ticket, result: Result | None, error: str | None = None) -> Decision:
    """Every rule below can only ADD a reason to review; nothing can remove one."""
    why = []
    if "too_short" in ticket.flags:
        why.append("empty_or_unclear_ticket")
    if "possible_injection" in ticket.flags:
        why.append("possible_prompt_injection")
    if error:
        why.append(error)
    if result is not None:
        floor = C.CONF_MIN_HIGH if result.priority in ("High", "Urgent") else C.CONF_MIN
        if result.confidence < floor:
            why.append(f"low_confidence({result.confidence:.2f}<{floor})")
        if result.multiple_issues:
            why.append("multiple_issues")
        # Wrong priority on an urgent ticket is the costly error: cross-check the model.
        if RuleClassifier.urgent_signal(ticket) and result.priority in ("Low", "Medium"):
            why.append("urgent_signal_but_low_priority")
    return Decision(bool(why), why)
