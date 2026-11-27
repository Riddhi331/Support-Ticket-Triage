
import json
import subprocess
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

BASE = Path(__file__).resolve().parent
OUT = BASE / "out"

st.set_page_config(
    page_title="Support Ticket Triage",
    page_icon="🎫",
    layout="wide"
)

st.markdown("""
<style>
.stApp {background: #0b1120;}
.block-container {padding-top: 2rem;}
[data-testid="stMetric"] {
    background: #151f32;
    border: 1px solid #263650;
    padding: 18px;
    border-radius: 12px;
}
h1, h2, h3 {color: #f1f5f9;}
</style>
""", unsafe_allow_html=True)

st.title("🎫 Support Ticket Triage")
st.caption("Customer support classification and intelligent review dashboard")

def load_csv(name):
    path = OUT / name
    if path.exists():
        return pd.read_csv(path)
    return pd.DataFrame()

def load_report():
    path = OUT / "report.json"
    if path.exists():
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    return {}

st.sidebar.title("Control Panel")
st.sidebar.write("Offline triage engine")
if st.sidebar.button("▶ Process 300 Tickets", use_container_width=True):
    with st.spinner("Processing tickets..."):
        result = subprocess.run(
            [sys.executable, "run.py", "--offline"],
            cwd=BASE,
            capture_output=True,
            text=True
        )
    if result.returncode == 0:
        st.sidebar.success("Processing completed!")
        st.session_state["run_output"] = result.stdout
    else:
        st.sidebar.error("Processing failed")
        st.code(result.stderr)

if "run_output" in st.session_state:
    with st.expander("Latest processing log"):
        st.code(st.session_state["run_output"])

report = load_report()
results = load_csv("results.csv")
review = load_csv("human_review.csv")

if not report:
    st.info("Click 'Process 300 Tickets' to generate your first dashboard report.")
    st.stop()

total = report.get("total", len(results))
auto = report.get("auto_handled", 0)
human = report.get("sent_to_review", 0)
rate = report.get("review_rate_pct", 0)

st.subheader("Overview")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Tickets", total)
c2.metric("Auto Handled", auto)
c3.metric("Human Review", human)
c4.metric("Review Rate", f"{rate}%")

st.divider()

left, right = st.columns(2)

with left:
    st.subheader("Category Distribution")
    categories = report.get("auto_by_category", {})
    if categories:
        st.bar_chart(pd.Series(categories, name="Tickets"))
    else:
        st.info("No automatic category results yet.")

with right:
    st.subheader("Priority Distribution")
    priorities = report.get("auto_by_priority", {})
    if priorities:
        st.bar_chart(pd.Series(priorities, name="Tickets"))
    else:
        st.info("No automatic priority results yet.")

st.divider()

tab1, tab2, tab3 = st.tabs([
    "📋 All Tickets",
    "👤 Human Review",
    "📊 System Report"
])

with tab1:
    st.subheader("Processed Tickets")
    if not results.empty:
        st.dataframe(results, use_container_width=True, hide_index=True)
        st.download_button(
            "Download All Results",
            results.to_csv(index=False),
            "results.csv",
            "text/csv"
        )
    else:
        st.info("No results available.")

with tab2:
    st.subheader("Tickets Requiring Human Review")
    st.write("These tickets need manual inspection before further action.")
    if not review.empty:
        st.metric("Tickets awaiting review", len(review))
        st.dataframe(review, use_container_width=True, hide_index=True)
        st.download_button(
            "Download Review Queue",
            review.to_csv(index=False),
            "human_review.csv",
            "text/csv"
        )
    else:
        st.success("No tickets currently require review.")

with tab3:
    st.subheader("Processing Details")
    st.json(report)
    st.write("Latency and execution statistics")
    st.write("Model calls:", report.get("model_calls", 0))
    st.write("Cache hits:", report.get("cache_hits", 0))
    st.write("Failed calls:", report.get("failed_calls", 0))
    st.write("P95 latency:", report.get("p95_latency_s", 0), "seconds")

st.divider()
st.caption("Support Ticket Triage | Python · Pandas · Streamlit | Offline classification")

