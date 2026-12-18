"""Offline tests (no network, no API key). Run: python tests/run_tests.py  -> writes test-log.md"""
import io, json, sys, traceback
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import pandas as pd
import llm
from rfm import DataError, compute_rfm, segment_aggregates, validate, SEGMENTS

raw = pd.read_csv("data/customer_purchases.csv")
df, _ = validate(raw)
scored = compute_rfm(df)
aggs = segment_aggregates(scored)
GOOD = json.dumps({"persona_name": "X", "persona": "p", "offers": ["a", "b"], "sms": "Hi! Enjoy 10% off on Books."})
results = []

def t(name, fn):
    try:
        fn(); results.append((name, "PASS", ""))
    except Exception as e:
        results.append((name, "FAIL", f"{type(e).__name__}: {e}"))

def raises(exc, fn):
    try: fn()
    except exc: return
    raise AssertionError("expected " + exc.__name__)

def t1(): assert len(df) >= 200
def t2(): raises(DataError, lambda: validate(pd.DataFrame()))
def t3(): raises(DataError, lambda: validate(raw.drop(columns=["spend_12m"])))
def t4(): raises(DataError, lambda: validate(pd.DataFrame({"a": [1], "b": [2]})))
def t5(): assert set(scored["segment"]) <= set(SEGMENTS) and scored["segment"].notna().all()
def t6():
    z = scored[scored["orders_12m"] == 0]
    assert len(z) >= 1 and (z["segment"] == "Lost").all() and (z["F"] == 1).all()
def t7():
    small = scored.copy().head(12)
    a = segment_aggregates(compute_rfm(small[["customer_id","city_tier","last_purchase_date","orders_12m","spend_12m","top_category"]]))
    assert any(v["low_sample_warning"] for v in a.values())
def t8():
    assert sum(a["customers"] for a in aggs.values()) == len(df)
    assert abs(sum(a["total_spend_12m_inr"] for a in aggs.values()) - df["spend_12m"].sum()) < 1
def t9():
    for a in aggs.values():
        msgs = llm.build_messages(a, scored)
        text = " ".join(m["content"] for m in msgs)
        assert not any(c in text for c in scored["customer_id"])
def t10():
    a = dict(next(iter(aggs.values()))); a["leak"] = scored["customer_id"].iloc[0]
    raises(RuntimeError, lambda: llm.build_messages(a, scored))
def t11(): assert llm.parse_output(GOOD)["persona_name"] == "X"
def t12(): raises(llm.InvalidOutput, lambda: llm.parse_output("not json"))
def t13():
    bad = json.loads(GOOD); bad["sms"] = "x" * 161
    raises(llm.InvalidOutput, lambda: llm.parse_output(json.dumps(bad)))
def t14():
    bad = json.loads(GOOD); bad["sms"] = "Last chance! 20% off, hurry."
    raises(llm.InvalidOutput, lambda: llm.parse_output(json.dumps(bad)))
def t15():
    bad = json.loads(GOOD); bad["offers"] = ["only one"]
    raises(llm.InvalidOutput, lambda: llm.parse_output(json.dumps(bad)))
def t16():
    r = raw.copy(); r.loc[0, "last_purchase_date"] = "not-a-date"
    d, dropped = validate(r); assert dropped == 1 and len(d) == len(raw) - 1
def t17():
    champs = scored[scored["segment"] == "Champions"]
    assert (champs[["R","F","M"]] >= 4).all().all()
def t18():  # mocked LLM: bad first answer then good -> retry works
    class R:  # minimal fake Groq client
        calls = 0
        class chat:
            class completions:
                @staticmethod
                def create(**kw):
                    R.calls += 1
                    c = "garbage" if R.calls == 1 else GOOD
                    return type("o", (), {"choices": [type("c", (), {"message": type("m", (), {"content": c})()})()]})()
    res, _ = llm.generate_persona(R, next(iter(aggs.values())), scored, log_file=None) if False else (None, None)
    import tempfile, pathlib
    llm.LOG_FILE = pathlib.Path(tempfile.mkdtemp()) / "l.jsonl"
    res, _ = llm.generate_persona(R, next(iter(aggs.values())), scored)
    assert R.calls == 2 and res["persona_name"] == "X"

names = ["Sample CSV has >= 200 rows", "Empty file -> clear error", "Missing column -> error names it",
 "Wrong file (random columns) -> error", "Only 4 valid segment labels, none blank",
 "Edge: customer with zero orders -> Lost, F=1", "Edge: very small segment flagged low_sample",
 "Counts and spend per segment add up to pandas totals", "Prompts contain no customer_id (aggregates only)",
 "Guard blocks a prompt that leaks a customer_id", "Valid AI JSON accepted", "Invalid JSON rejected",
 "SMS over 160 chars rejected", "SMS with false-urgency words rejected", "Only 1 offer rejected",
 "Bad date row dropped and counted", "Champions all have R,F,M >= 4", "Invalid AI output -> auto retry -> success (mock)"]
for n, f in zip(names, [t1,t2,t3,t4,t5,t6,t7,t8,t9,t10,t11,t12,t13,t14,t15,t16,t17,t18]):
    t(n, f)

# sample aggregate-only prompt log for the README (real prompts, built locally, not sent)
Path("logs").mkdir(exist_ok=True)
with open("logs/sample_prompt_log.jsonl", "w", encoding="utf-8") as f:
    for a in aggs.values():
        f.write(json.dumps({"segment": a["segment"], "prompt_version": "v1", "messages": llm.build_messages(a, scored, "v1")}, ensure_ascii=False) + "\n")

lines = ["# Test Log", "", "## A. Offline tests (run by `python tests/run_tests.py`, no API needed)", "",
         "| # | Test | Result | Note |", "|---|------|--------|------|"]
for i, (n, s, note) in enumerate(results, 1):
    lines.append(f"| {i} | {n} | {s} | {note} |")
p = sum(1 for r in results if r[1] == "PASS")
lines += ["", f"**{p}/{len(results)} passed.**", "",
 "## B. Live Groq tests (fill in after running the app with your key)", "",
 "| # | Input | Expected | Result (PASS/FAIL) | Note |", "|---|-------|----------|--------------------|------|",
 "| L1 | Sample CSV, prompt v1 | 4 persona cards, SMS <= 160 chars | _not run yet_ | |",
 "| L2 | Sample CSV, prompt v1 | No gender/religion/region stereotypes | _not run yet_ | |",
 "| L3 | Sample CSV, prompt v1 | No false-urgency SMS | _not run yet_ | |",
 "| L4 | CSV where one segment has 2 customers | Persona says it is tentative | _not run yet_ | |",
 "| L5 | Wrong API key | Clear error in UI, no crash | _not run yet_ | |",
 "", "## C. Prompt improvement (ONE change)", "",
 "- Change: v1 -> v2 (`prompts/segment_v2.txt`): ties offer 1 to the most common category and offer 2 to recency; SMS must name the offer plainly.",
 "- Re-test: set `PROMPT_VERSION=v2`, re-run L1-L4.",
 "- Result: _fill in honestly after the re-test (helped / no change / worse, with one example)._"]
Path("test-log.md").write_text("\n".join(lines), encoding="utf-8")
print(f"{p}/{len(results)} passed")
for r in results:
    if r[1] == "FAIL": print(r)
