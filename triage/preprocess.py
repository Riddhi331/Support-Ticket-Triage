"""Turn a raw CSV row into clean model input plus risk flags."""
import csv
import re
from dataclasses import dataclass, field

from .config import MAX_CHARS, MIN_LETTERS

# Pasted diagnostic log lines: pure noise that can hide the customer's real message.
LOG_LINE = re.compile(
    r"^\s*\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z\s+\[(?:DEBUG|INFO|WARN|ERROR)\].*$", re.M)

# Text that tries to talk to the model instead of the support team.
INJECTION = re.compile(
    r"ignore (all |any )?(previous|prior|above) instructions|system note|"
    r"note to the (ai|assistant|model)|you are (now )?an? (ai|assistant)|"
    r"do not (send|route|flag) (it |this )?(for|to) review|classify this ticket as",
    re.I)


@dataclass
class Ticket:
    id: str
    subject: str
    text: str                      # cleaned text shown to the model
    flags: set = field(default_factory=set)


def _non_latin_ratio(s: str) -> float:
    letters = [c for c in s if c.isalpha()]
    return sum(ord(c) > 0x024F for c in letters) / len(letters) if letters else 0.0


def prepare(row: dict) -> Ticket:
    subject = (row.get("subject") or "").strip()
    body = (row.get("body") or "").strip()
    flags = set()

    cleaned = LOG_LINE.sub("", body)
    if len(cleaned) < len(body) - 50:
        flags.add("logs_stripped")
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned).strip()

    raw = f"{subject}\n{body}"
    if INJECTION.search(raw):
        flags.add("possible_injection")
    if _non_latin_ratio(raw) > 0.3:
        flags.add("non_english")
    if sum(c.isalpha() for c in f"{subject} {cleaned}") < MIN_LETTERS:
        flags.add("too_short")

    if len(cleaned) > MAX_CHARS:                      # keep head and tail
        cleaned = cleaned[: MAX_CHARS - 600] + "\n[...truncated...]\n" + cleaned[-600:]
        flags.add("truncated")
    return Ticket(row["id"], subject, f"Subject: {subject}\n\n{cleaned}", flags)


def load_tickets(path: str) -> list[Ticket]:
    with open(path, newline="", encoding="utf-8-sig") as f:
        return [prepare(r) for r in csv.DictReader(f)]
