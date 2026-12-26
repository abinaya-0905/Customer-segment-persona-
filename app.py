import html
import os
import altair as alt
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
COLORS = {"Champions": "#1F8A5B", "Loyal": "#5B4BDB", "At Risk": "#E08A00", "Lost": "#C2415B"}
ICONS = {"Champions": "🏆", "Loyal": "💜", "At Risk": "⚠️", "Lost": "💤"}
st.markdown("""<style>
.hero{background:linear-gradient(135deg,#3B1F6B,#8B2F7A);color:#fff;border-radius:22px;padding:28px 22px;margin-bottom:18px}
.hero h1{color:#fff;font-size:2rem;line-height:1.2;padding:0 0 8px}
.hero p{margin:0 0 16px;opacity:.92}
.pill{display:inline-block;padding:4px 12px;border-radius:99px;margin:4px 6px 0 0;color:#fff;font-size:.85rem;font-weight:600}
[data-testid="stMetric"]{border:1px solid rgba(139,47,122,.35);border-radius:14px;padding:12px}
.step{border:1px solid rgba(139,47,122,.35);border-radius:14px;padding:12px 14px;margin-bottom:8px}
.sms{background:#DCF3E5;color:#10281B;border-radius:18px 18px 18px 4px;padding:12px 16px;max-width:340px}
</style>""", unsafe_allow_html=True)
pills = "".join(f'<span class="pill" style="background:{c}">{ICONS[n]} {n}</span>' for n, c in COLORS.items())
st.markdown(f'<div class="hero"><h1>🎯 Customer Segment Persona Builder</h1>'
            f'<p>See who your customers are, then get a persona, two offers and an SMS for each group. '
            f'The AI only sees group totals, never a customer.</p>{pills}</div>', unsafe_allow_html=True)


def get_api_key():
    try:
        if "GROQ_API_KEY" in st.secrets:
            return st.secrets["GROQ_API_KEY"]
    except Exception:
        pass
    return os.getenv("GROQ_API_KEY")


for col, (title, text) in zip(st.columns(3), [("1. Upload", "Add a CSV or use the sample."),
        ("2. Segment", "Customers are grouped by how recently, how often and how much they buy."),
        ("3. Generate", "Open the Personas tab and tap the button.")]):
    col.markdown(f'<div class="step"><b>{title}</b><br>{text}</div>', unsafe_allow_html=True)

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

# ---------- 2. RFM (pandas only) ----------
scored = compute_rfm(df)
aggs = segment_aggregates(scored)
summary = pd.DataFrame(aggs.values()).set_index("segment")[
    ["customers", "avg_days_since_last_purchase", "avg_orders_12m", "avg_spend_12m_inr", "total_spend_12m_inr"]]

total_spend = df["spend_12m"].sum()
champ = aggs.get("Champions", {}).get("share_of_total_spend_pct", 0)
m1, m2, m3 = st.columns(3)
m1.metric("Customers", f"{len(df):,}")
m2.metric("Total spend", f"₹{total_spend / 100000:,.1f} lakh")
m3.metric("Champions' share of spend", f"{champ}%")

tab_seg, tab_ai, tab_data = st.tabs(["📊 Segments", "✨ Personas", "🗂️ Data"])


def bar(column, title):
    data = summary.reset_index()
    chart = alt.Chart(data, title=title).mark_bar(cornerRadiusEnd=6).encode(
        y=alt.Y("segment:N", sort=list(COLORS), title=None),
        x=alt.X(f"{column}:Q", title=None),
        color=alt.Color("segment:N", scale=alt.Scale(domain=list(COLORS), range=list(COLORS.values())), legend=None),
        tooltip=["segment", column])
    st.altair_chart(chart, use_container_width=True)


with tab_seg:
    bar("customers", "Customers in each segment")
    bar("total_spend_12m_inr", "Total spend in each segment (INR)")
    st.dataframe(summary, use_container_width=True)
with tab_data:
    st.dataframe(df.head(20), use_container_width=True)
for seg, a in aggs.items():
    if a["low_sample_warning"]:
        st.warning(f"'{seg}' has only {a['customers']} customer(s). Persona will be tentative.")
missing_segs = [s for s in SEGMENTS if s not in aggs]
if missing_segs:
    st.info(f"No customers fell in: {', '.join(missing_segs)}.")
with tab_data:
    with st.expander("Scored customers (local only, never sent to AI)"):
        st.dataframe(scored, use_container_width=True)

# ---------- 3. AI personas ----------
with tab_ai:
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
            st.markdown(f'<span class="pill" style="background:{COLORS[seg]}">{ICONS[seg]} {seg}</span>', unsafe_allow_html=True)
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
            st.markdown(f'<div class="sms">{html.escape(d["sms"])}</div>', unsafe_allow_html=True)
            st.caption(f"{len(d['sms'])}/160 characters")
            with st.expander("Prompt sent (aggregates only)"):
                st.json(r["prompt"])

    done = [{"segment": k, "persona": v["data"]["persona_name"], "description": v["data"]["persona"],
             "offer_1": v["data"]["offers"][0], "offer_2": v["data"]["offers"][1], "sms": v["data"]["sms"]}
            for k, v in st.session_state.get("results", {}).items() if v["ok"]]
    if done:
        st.download_button("Download personas (CSV)", pd.DataFrame(done).to_csv(index=False).encode("utf-8-sig"),
                           "personas.csv", "text/csv")
