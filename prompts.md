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
**Before output:** 
Here's a starter persona you can adapt. I don't know what you sell yet, so treat the details as placeholders to check against your real customers.

**"Regular Riya", the loyal customer**

- **Profile:** She's 25–35, works or studies nearby, and manages a budget but will pay a bit more for something reliable.
- **How she found you:** A friend recommended you, or she tried you once out of convenience.
- **Why she stays:** Quality is consistent, you're easy to deal with, and she feels recognised.
- **What she wants:** A smooth, quick purchase, honest information and a small reward for coming back.
- **Frustrations:** Sudden price rises, items being unavailable, slow replies and offers meant only for new customers.
- **Where to reach her:** WhatsApp, Instagram and in person.
- **What would make her leave:** A few bad experiences in a row, especially if nobody acknowledges them.
- **How to keep her:** Offer early access or a loyalty perk, ask for her feedback and act on it.

What does your business sell, and what have you noticed about the people who keep coming back? With that, I can replace the guesses with a persona that fits them.
**After output:**
**Persona: The Frequent Loyalist**

This customer shops often and recently, averaging 20.9 orders and ₹33,858 in spend per year, with 19 days since the last purchase. Champions make up 25.5% of customers (62 people) but contribute 64.9% of total spend, so retaining them is a high priority. Their most common top categories are Electronics (27% of the group), Books (23%) and Groceries (16%), so messaging should reflect each customer's own top category rather than assume one shared interest.

**Offers**

1. **Champions Early Access:** Give early access to new launches and sales in the customer's top category. This rewards loyalty without relying on blanket discounts.
2. **Next-Order Reward:** Give bonus loyalty points or free delivery on the next order, with a reminder timed around the 19-day average. Test this timing, since average recency is not the same as the gap between orders.

**SMS**

> [Brand]: You're one of our most loyal shoppers! Enjoy early access to new deals in your favourite category. Shop now: [link] T&C apply

This is under 160 characters with the placeholders as written. Check the length again after adding the real brand name and link.

**Score:** before 2/5, after 5/5

**What improved:** After adding data, the AI used real numbers instead of guessing and also wrote an SMS.
Note: the "after" prompt was run with the Champions segment statistics, so its output describes Champions.

## 2. Promotional SMS

**Before**
```
Write an SMS for a sale.
```
**After**
```
Write a friendly SMS, max 160 characters, offering 10% off books to repeat customers. No deadlines, stock claims or words like "hurry". Give 2 options with character counts.
```
**Before output:**
SALE ALERT! Get up to [X]% OFF at [Store Name], [start date] to [end date] only. Hurry, limited stock! Shop now: [link] T&C apply. Reply STOP to opt out. Fill in the bracketed details with your store name, discount, dates and link. If you're sending it in bulk in India, the sender ID and message template usually need to be registered under TRAI's DLT system first.

**After output:** 
**Option 1** (91 characters)

Hi! Thanks for shopping with us again. Enjoy 10% off books as our thank-you. Happy reading!

**Option 2** (128 characters)

Hello, book lover! It's lovely having you back. Here's 10% off books, just for being a returning customer. Enjoy your next read!

**Score:** before 3/5, after 5/5

**What improved:** The new SMS has a clear offer and no false urgency or made-up stock claim.

## 3. Text summary

**Before**
```
Summarise this.
```
**After**
```
Summarise the text below in 3 bullet points, under 15 words each, for a busy manager. Use only facts in the text.
The app groups customers into Champions, Loyal, At Risk and Lost using pandas. It then asks an AI model to write a persona, two offers and an SMS for each group. Only group totals are sent to the AI, never customer IDs. Each AI reply is checked, and invalid replies are retried once.
```
**Before output:** The app uses pandas to sort customers into four groups (Champions, Loyal, At Risk and Lost), then has an AI model write a persona, two offers and an SMS for each. The AI sees only group totals, never customer IDs, and each reply is checked, with one retry if it's invalid.

**After output:** 
- The app uses pandas to group customers: Champions, Loyal, At Risk, Lost.
- AI writes a persona, two offers and an SMS for each group.
- AI gets only group totals, never IDs; invalid replies are retried once.

**Score:** before 3/5, after 5/5

**What improved:** The summary changed from a long paragraph to three short, clear bullets that are easy to read.

## 4. Professional email

**Before**
```
Write an email to my trainer.
```
**After**
```
Write a polite email under 100 words to my trainer at T.I.M.E. Chennai saying I have updated my portfolio repo and asking for a re-check. Include a subject line and sign as Abinaya L.
```
**Before output:**

 Dear [Trainer's Name],

I hope you are doing well. I was part of the animal cell culture internship at Sathyabama Research Park from 11 to 25 May 2026.

Our team is revising our report, "Advanced In Vitro and In Vivo Research in Animal Cell Culture". Could you please review it and share your suggestions? I can send the draft at your convenience.

Thank you for your time and guidance.

Regards,
Abinaya L

I've drafted two options around your internship: one asking for feedback on your report, and one thanking your trainer. If you meant something else, such as leave or a certificate, what should the email say?

**After output:** 

Subject: Updated Portfolio Repository – Request for Re-check

Dear Sir/Madam,

I hope you are doing well. I have updated my portfolio repository and would be grateful if you could re-check it when you have time.

Please let me know if any further changes are needed. Thank you for your guidance and support.

Regards,
Abinaya L

**Score:** before 2/5, after 5/5

**What improved:** The new email has a clear subject, asks the trainer to re-check my updated portfolio repo and is signed with my name.

## 5. Debugging

**Before**
```
Fix my code.
```
**After**
```
This Python code should return the average spend (200) but instead returns 300. Explain the cause in 2 lines, then show the smallest fix and how to test it.

def average_spend(amounts):
    return sum(amounts) / (len(amounts) - 1)

print(average_spend([100, 200, 300]))
```
**Before output:** Your code didn't come through. Paste it here or attach a screenshot, and tell me what's going wrong (the error message, or the output you expected and what you got).

**After output:** 
**Cause:** The function divides by `len(amounts) - 1`, which is 2, although there are 3 values.
So it calculates 600 / 2 = 300 instead of 600 / 3 = 200.

**Smallest fix:** remove the `- 1`.

```python
def average_spend(amounts):
    return sum(amounts) / len(amounts)
```

**Test:**

```python
assert average_spend([100, 200, 300]) == 200
assert average_spend([50]) == 50   # the old code divides by zero here
print("All tests passed")
```

An empty list will still raise `ZeroDivisionError`, so add a check if that can happen in your data.

**Score:** before 2/5, after 5/5

**What improved:**  With the code and expected result given, the AI found the cause, gave a small fix and showed how to test it.
