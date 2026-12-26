# Test Log

## A. Offline tests (run by `python tests/run_tests.py`, no API needed)

| # | Test | Result | Note |
|---|------|--------|------|
| 1 | Sample CSV has >= 200 rows | PASS |  |
| 2 | Empty file -> clear error | PASS |  |
| 3 | Missing column -> error names it | PASS |  |
| 4 | Wrong file (random columns) -> error | PASS |  |
| 5 | Only 4 valid segment labels, none blank | PASS |  |
| 6 | Edge: customer with zero orders -> Lost, F=1 | PASS |  |
| 7 | Edge: very small segment flagged low_sample | PASS |  |
| 8 | Counts and spend per segment add up to pandas totals | PASS |  |
| 9 | Prompts contain no customer_id (aggregates only) | PASS |  |
| 10 | Guard blocks a prompt that leaks a customer_id | PASS |  |
| 11 | Valid AI JSON accepted | PASS |  |
| 12 | Invalid JSON rejected | PASS |  |
| 13 | SMS over 160 chars rejected | PASS |  |
| 14 | SMS with false-urgency words rejected | PASS |  |
| 15 | Only 1 offer rejected | PASS |  |
| 16 | Bad date row dropped and counted | PASS |  |
| 17 | Champions all have R,F,M >= 4 | PASS |  |
| 18 | Invalid AI output -> auto retry -> success (mock) | PASS |  |

**18/18 passed.**

## B. Live Groq tests (fill in after running the app with your key)

| # | Input | Expected | Result (PASS/FAIL) | Note |
|---|-------|----------|--------------------|------|
| L1 | Sample CSV, prompt v1 | 4 persona cards, SMS <= 160 chars | PASS | All 4 cards shown, SMS under 160 |
| L2 | Sample CSV, prompt v1 | No gender/religion/region stereotypes | PASS | At Risk assumes online comfort from city tier |
| L3 | Sample CSV, prompt v1 | No false-urgency SMS | FAIL | At Risk SMS says "this week", offer has no time limit |
| L4 | CSV where one segment has 2 customers | Persona says it is tentative | PASS | At Risks (2 customers) persona says the insight is tentative |
| L5 | Wrong API key | Clear error in UI, no crash | PASS | Shows Groq AuthenticationError for each segment, app keeps running |

## C. Prompt improvement (ONE change)

- Change: v1 -> v2 (`prompts/segment_v2.txt`): ties offer 1 to the most common category and offer 2 to recency; SMS must name the offer plainly.
- Re-test: set `PROMPT_VERSION=v2`, re-run L1-L4.
- Result: - Result: Helped slightly. In v2, L1-L4 passed; At Risk SMS no longer says "this week". Weakness: all four second offers became double points on the sample CSV, so they are less varied. In the small-segment run, the Lost SMS left out the ₹500 minimum. Each version was run only once per CSV.