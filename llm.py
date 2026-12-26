"""Groq calls. Only segment-level aggregates are ever sent."""
import json, os, re, time
from pathlib import Path

from rfm import assert_aggregate_only

BASE = Path(__file__).parent
MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
PROMPT_VERSION = os.getenv("PROMPT_VERSION", "v1")
LOG_FILE = BASE / "logs" / "prompt_log.jsonl"
URGENCY = ["hurry", "last chance", "act now", "only today", "today only", "expires tonight", "ends tonight",
           "limited stock", "don't miss", "dont miss", "running out", "final call", "before it's gone"]


class InvalidOutput(ValueError):
    pass


def load_prompts(version=None):
    version = version or PROMPT_VERSION
    system = (BASE / "prompts" / "system.txt").read_text(encoding="utf-8")
    template = (BASE / "prompts" / f"segment_{version}.txt").read_text(encoding="utf-8")
    return system, template


def build_messages(agg, df, version=None):
    system, template = load_prompts(version)
    user = template.replace("{AGGREGATES_JSON}", json.dumps(agg, indent=2, ensure_ascii=False))
    assert_aggregate_only(system + user, df)       # critical rule enforced in code
    return [{"role": "system", "content": system}, {"role": "user", "content": user}]


def log_prompt(segment, messages, model, version, log_file=None):
    log_file = log_file or LOG_FILE  # read at call time, so tests can redirect it
    log_file.parent.mkdir(exist_ok=True)
    rec = {"ts": time.strftime("%Y-%m-%d %H:%M:%S"), "segment": segment, "model": model,
           "prompt_version": version or PROMPT_VERSION, "messages": messages}
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")


def parse_output(text):
    """Validate the AI JSON. Raises InvalidOutput with a clear message."""
    try:
        data = json.loads(re.sub(r"^```(?:json)?|```$", "", text.strip(), flags=re.M).strip())
    except Exception:
        raise InvalidOutput("AI did not return valid JSON.")
    if not isinstance(data, dict):
        raise InvalidOutput("AI output is not a JSON object.")
    for k in ("persona_name", "persona", "offers", "sms"):
        if k not in data:
            raise InvalidOutput(f"AI output is missing '{k}'.")
    if not (isinstance(data["offers"], list) and len(data["offers"]) == 2 and all(isinstance(o, str) and o.strip() for o in data["offers"])):
        raise InvalidOutput("AI must return exactly 2 offers.")
    if not all(isinstance(data[k], str) and data[k].strip() for k in ("persona_name", "persona", "sms")):
        raise InvalidOutput("AI returned an empty field.")
    if len(data["sms"]) > 160:
        raise InvalidOutput(f"SMS is {len(data['sms'])} characters (max 160).")
    low = data["sms"].lower()
    hit = [w for w in URGENCY if w in low]
    if hit:
        raise InvalidOutput(f"SMS uses false-urgency wording ({hit[0]}).")
    return data


def generate_persona(client, agg, df, model=None, version=None, retries=1):
    """Returns (result_dict, messages). Raises InvalidOutput or API errors to the caller."""
    model = model or MODEL
    messages = build_messages(agg, df, version)
    log_prompt(agg["segment"], messages, model, version)
    last = None
    for attempt in range(retries + 1):
        msgs = messages if attempt == 0 else messages + [
            {"role": "user", "content": f"Your last answer was rejected: {last}. Return corrected JSON only."}]
        resp = client.chat.completions.create(model=model, messages=msgs, temperature=0.4,
                                              response_format={"type": "json_object"})
        try:
            return parse_output(resp.choices[0].message.content), messages
        except InvalidOutput as e:
            last = str(e)
    raise InvalidOutput(last)
