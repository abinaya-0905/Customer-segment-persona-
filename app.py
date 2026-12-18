import os
import pandas as pd
import streamlit as st

import llm
from rfm import DataError, SEGMENTS, compute_rfm, segment_aggregates, validate

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

st.set_page_config(page_title="Customer Segment Persona Builder", page_icon="🎯", layout="wide")
st.title("🎯 Customer Segment Persona Builder")
st.caption("RFM segments with pandas → personas, offers and SMS with Groq. Only segment aggregates are sent to the AI.")


def get_api_key():
    try:
        if "GROQ_API_KEY" in st.secrets:
            return st.secrets["GROQ_API_KEY"]
    except Exception:
        pass
    return os.getenv("GROQ_API_KEY")


# ---------- 1. Upload ----------
up = st.file_uploader("Upload customer_purchases.csv", type=["csv"])
use_sample = st.checkbox("Use sample CSV (data/customer_purchases.csv)", value=up is None)
try:
    if up is not None:
        raw = pd.read_csv(up)
    elif use_sample:
        raw = pd.read_csv("data/customer_purchases.csv")
    else:
        st.info("Upload a CSV or tick the sample option.")
        st.stop()
    df, dropped = validate(raw)
except pd.errors.EmptyDataError:
    st.error("The file is empty. Please upload a CSV with data rows.")
    st.stop()
except DataError as e:
    st.error(str(e))
    st.stop()
except Exception:
    st.error("Could not read this file as a CSV. Please upload customer_purchases.csv.")
    st.stop()

if dropped:
    st.warning(f"{dropped} row(s) with invalid date/number were ignored.")
if len(df) < 200:
    st.warning(f"Only {len(df)} rows. The assignment expects at least 200 for stable segments.")

st.subheader("Data preview")
st.dataframe(df.head(20), use_container_width=True)

# ---------- 2. RFM (pandas only) ----------
scored = compute_rfm(df)
aggs = segment_aggregates(scored)
summary = pd.DataFrame(aggs.values()).set_index("segment")[
    ["customers", "avg_days_since_last_purchase", "avg_orders_12m", "avg_spend_12m_inr", "total_spend_12m_inr"]]

st.subheader("RFM segments")
c1, c2 = st.columns(2)
with c1:
    st.markdown("**Segment size (customers)**")
    st.bar_chart(summary["customers"])
with c2:
    st.markdown("**Segment value (total spend, INR)**")
    st.bar_chart(summary["total_spend_12m_inr"])
st.dataframe(summary, use_container_width=True)
for seg, a in aggs.items():
    if a["low_sample_warning"]:
        st.warning(f"'{seg}' has only {a['customers']} customer(s). Persona will be tentative.")
missing_segs = [s for s in SEGMENTS if s not in aggs]
if missing_segs:
    st.info(f"No customers fell in: {', '.join(missing_segs)}.")
with st.expander("Scored customers (local only, never sent to AI)"):
    st.dataframe(scored, use_container_width=True)

# ---------- 3. AI personas ----------
st.subheader("Personas, offers and SMS")
st.caption(f"Model: {llm.MODEL} | Prompt version: {llm.PROMPT_VERSION}")
if st.button("Generate personas", type="primary"):
    key = get_api_key()
    if not key:
        st.error("GROQ_API_KEY not found. Add it to Streamlit secrets or a .env file.")
        st.stop()
    from groq import Groq
    client = Groq(api_key=key)
    st.session_state["results"] = {}
    with st.spinner("Asking Groq..."):
        for seg, a in aggs.items():
            try:
                res, msgs = llm.generate_persona(client, a, scored)
                st.session_state["results"][seg] = {"ok": True, "data": res, "prompt": msgs}
            except llm.InvalidOutput as e:
                st.session_state["results"][seg] = {"ok": False, "error": f"AI output was invalid: {e}"}
            except RuntimeError as e:
                st.session_state["results"][seg] = {"ok": False, "error": str(e)}
            except Exception as e:
                st.session_state["results"][seg] = {"ok": False, "error": f"Groq API error: {type(e).__name__}. Check key, model name or rate limit, then retry."}

for seg, r in st.session_state.get("results", {}).items():
    with st.container(border=True):
        a = aggs[seg]
        st.markdown(f"### {seg} · {a['customers']} customers ({a['share_of_customers_pct']}%)")
        if not r["ok"]:
            st.error(f"{seg}: {r['error']}")
            continue
        d = r["data"]
        st.markdown(f"**{d['persona_name']}**")
        st.write(d["persona"])
        st.markdown("**Campaign offers**")
        for o in d["offers"]:
            st.markdown(f"- {o}")
        st.markdown("**SMS**")
        st.code(d["sms"], language=None)
        st.caption(f"{len(d['sms'])}/160 characters")
        with st.expander("Prompt sent (aggregates only)"):
            st.json(r["prompt"])
