# AI coding: bug found and fixed

**Code:** `log_prompt` in `llm.py`. AI (Claude) spotted the bug while reviewing the repo.

**Bug:** the default `log_file=LOG_FILE` is fixed when the function is defined. Test 18 changes `llm.LOG_FILE` to a temporary file, but the log still went to the real `logs/prompt_log.jsonl`.

**Before**
```python
def log_prompt(segment, messages, model, version, log_file=LOG_FILE):
    log_file.parent.mkdir(exist_ok=True)
```
**After**
```python
def log_prompt(segment, messages, model, version, log_file=None):
    log_file = log_file or LOG_FILE
    log_file.parent.mkdir(exist_ok=True)
```
**Check:** change `llm.LOG_FILE`, call `log_prompt`, and confirm the new file gets the line.
**Result:** ran the check after the fix; the new file was created (True).