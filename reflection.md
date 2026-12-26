# Reflection (draft: rewrite in your own words)

I built a Customer Segment Persona Builder using pandas, Streamlit and Groq. The main idea I took from it is to let code do the calculations and let AI do the writing. Sending only segment totals to the model protects customer details.

AI output cannot be trusted without checks. The app therefore checks for valid JSON, exactly two offers, a short SMS and no false urgency, and retries once if a check fails. A code review also found a logging bug in code that had passing tests, so passing tests do not prove everything works.

Something I found difficult: ______

Next, I would compare the two prompt versions on real outputs and record which one is better.
