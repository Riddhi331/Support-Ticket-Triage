"""Write results.csv (required format), human_review.csv, and print the run report."""
import csv
import json
import os
from collections import Counter


def write_outputs(rows, outdir):
    os.makedirs(outdir, exist_ok=True)
    with open(os.path.join(outdir, "results.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "category", "priority", "needs_review"])
        for r in rows:
            res = r["result"]
            auto = not r["needs_review"] and res
            w.writerow([r["id"], res.category if auto else "", res.priority if auto else "",
                        "yes" if r["needs_review"] else "no"])
    with open(os.path.join(outdir, "human_review.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "subject", "why_flagged", "suggested_category", "suggested_priority",
                    "model_confidence", "model_reason"])
        for r in rows:
            if r["needs_review"]:
                res = r["result"]
                w.writerow([r["id"], r["subject"], "; ".join(r["reasons"]),
                            res.category if res else "", res.priority if res else "",
                            f"{res.confidence:.2f}" if res else "", res.reason if res else ""])


def summarise(rows, elapsed):
    n = len(rows)
    review = [r for r in rows if r["needs_review"]]
    auto = [r for r in rows if not r["needs_review"]]
    reasons = Counter(x.split("(")[0] for r in review for x in r["reasons"])
    lat = sorted(r["latency"] for r in rows)
    called = [r for r in rows if r["result"] and not r["cached"]]
    s = {
        "total": n, "auto_handled": len(auto), "sent_to_review": len(review),
        "review_rate_pct": round(100 * len(review) / n, 1),
        "review_reasons": dict(reasons.most_common()),
        "auto_by_category": dict(Counter(r["result"].category for r in auto)),
        "auto_by_priority": dict(Counter(r["result"].priority for r in auto)),
        "model_calls": len(called), "cache_hits": sum(r["cached"] for r in rows),
        "failed_calls": sum(1 for r in rows if r["error"] and r["error"] != "llm_circuit_open"),
        "tokens_used": sum(r["result"].tokens for r in called),
        "p50_latency_s": round(lat[n // 2], 2), "p95_latency_s": round(lat[int(.95 * (n - 1))], 2),
        "wall_time_s": round(elapsed, 1),
        "urgent_or_high_auto": sum(r["result"].priority in ("Urgent", "High") for r in auto),
    }
    return s


def print_report(s):
    print("\n" + "=" * 52 + "\n TRIAGE REPORT\n" + "=" * 52)
    print(f" Tickets processed : {s['total']}")
    print(f" Auto-handled      : {s['auto_handled']}")
    print(f" Sent to review    : {s['sent_to_review']}  ({s['review_rate_pct']}%)")
    print(f" Why reviewed      : {s['review_reasons']}")
    print(f" Auto by category  : {s['auto_by_category']}")
    print(f" Auto by priority  : {s['auto_by_priority']}")
    print(f" Model calls {s['model_calls']} | cache hits {s['cache_hits']} | "
          f"failed {s['failed_calls']} | tokens {s['tokens_used']}")
    print(f" Latency p50 {s['p50_latency_s']}s  p95 {s['p95_latency_s']}s  "
          f"(wall {s['wall_time_s']}s)")
    print("=" * 52)
