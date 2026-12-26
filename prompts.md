# Prompt Templates

Score each output out of 5: 1 point each for accuracy, relevance, format, tone and following limits.

## 1. Customer persona

**Before**
```
Write a persona for my loyal customers.
```
**After**
```
You are a marketing analyst for an Indian e-commerce brand. Using only these segment statistics: [paste one JSON from logs/sample_prompt_log.jsonl], write a behaviour-based persona in 3-4 sentences, 2 offers and an SMS under 160 characters. No stereotypes, no invented numbers.
```
**Before output:** _paste_

**After output:** _paste_

**Score:** before __/5, after __/5

**What improved:** _one line_

## 2. Promotional SMS

**Before**
```
Write an SMS for a sale.
```
**After**
```
Write a friendly SMS, max 160 characters, offering 10% off books to repeat customers. No deadlines, stock claims or words like "hurry". Give 2 options with character counts.
```
**Before output:** _paste_

**After output:** _paste_

**Score:** before __/5, after __/5

**What improved:** _one line_

## 3. Text summary

**Before**
```
Summarise this.
```
**After**
```
Summarise the text below in 3 bullet points, under 15 words each, for a busy manager. Use only facts in the text.
[paste text]
```
**Before output:** _paste_

**After output:** _paste_

**Score:** before __/5, after __/5

**What improved:** _one line_

## 4. Professional email

**Before**
```
Write an email to my trainer.
```
**After**
```
Write a polite email under 100 words to my trainer at T.I.M.E. Chennai saying I have updated my portfolio repo and asking for a re-check. Include a subject line and sign as Abinaya L.
```
**Before output:** _paste_

**After output:** _paste_

**Score:** before __/5, after __/5

**What improved:** _one line_

## 5. Debugging

**Before**
```
Fix my code.
```
**After**
```
This Python code should [expected behaviour] but instead [actual behaviour]. Explain the cause in 2 lines, then show the smallest fix and how to test it.
[paste code]
```
**Before output:** _paste_

**After output:** _paste_

**Score:** before __/5, after __/5

**What improved:** _one line_
