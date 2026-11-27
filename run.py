#!/usr/bin/env python3
"""Support ticket triage CLI.   python run.py [--offline] [--chaos 0.2] [--limit N]"""
import argparse
import json
import os
import time

from triage.classifiers import Chaos, LLMClassifier, RuleClassifier
from triage.pipeline import run
from triage.preprocess import load_tickets
from triage.report import print_report, summarise, write_outputs

ap = argparse.ArgumentParser()
ap.add_argument("--input", default="data/tickets.csv")
ap.add_argument("--out", default="out")
ap.add_argument("--offline", action="store_true", help="rule-based classifier, no API")
ap.add_argument("--chaos", type=float, default=0.0, help="simulate LLM failures (0-1)")
ap.add_argument("--limit", type=int, default=0)
a = ap.parse_args()

tickets = load_tickets(a.input)[: a.limit or None]
if a.offline or not os.getenv("ANTHROPIC_API_KEY"):
    print("[info] using OFFLINE rule classifier")
    clf = RuleClassifier()
else:
    clf = LLMClassifier()
if a.chaos:
    clf = Chaos(clf, a.chaos)

t0 = time.time()
rows = run(tickets, clf)
write_outputs(rows, a.out)
summary = summarise(rows, time.time() - t0)
with open(os.path.join(a.out, "report.json"), "w") as f:
    json.dump(summary, f, indent=2)
print_report(summary)
print(f" Files: {a.out}/results.csv  {a.out}/human_review.csv  {a.out}/report.json")
