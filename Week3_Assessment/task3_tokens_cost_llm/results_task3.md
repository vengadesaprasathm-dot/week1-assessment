## 1. Token counts  - source: tiktoken cl100k_base (exact)

| Text | Words | Characters | Tokens | Words per token |
|---|---|---|---|---|
| Short English sentence | 12 | 63 | 13 | 0.92 |
| Business paragraph | 47 | 274 | 51 | 0.92 |
| Python code | 9 | 83 | 29 | 0.31 |
| IDs and numbers | 10 | 77 | 38 | 0.26 |

Typical rule of thumb: English prose ~0.75 words/token; code and IDs split into more tokens, so they have fewer words per token.

## 2. Monthly cost estimate (300 chats/day, 1200 input + 300 output tokens, 30 days)

Prices used: $3.0/1M input, $15.0/1M output (PLACEHOLDERS until the trainer's prices are entered)

| Item | Calculation | Value |
|---|---|---|
| Input tokens / month | 300 x 1200 x 30 | 10,800,000 |
| Output tokens / month | 300 x 300 x 30 | 2,700,000 |
| Input cost | 10.80M x $3.0 | $32.40 |
| Output cost | 2.70M x $15.0 | $40.50 |
| **Total / month** | | **$72.90** |
| Cost per chat | | $0.0081 |

## 3. Temperature 0 vs 1.0 - same prompt, 5 runs each

Prompt: "Write a one-sentence tagline for a company that sells reusable water bottles."

Mode: **NOT A REAL LLM - toy softmax-sampling demo of the mechanism (no API key available here). Re-run with ANTHROPIC_API_KEY for real model output**

| Temperature | Unique outputs (of 5) | Avg pairwise similarity (Jaccard) | Sample outputs |
|---|---|---|---|
| 0.0 | 1 | 1.00 | Sip sustainably, live boldly. / Sip sustainably, live boldly. / Sip sustainably, live boldly. |
| 1.0 | 3 | 0.20 | Sip sustainably, live boldly. / Refill. Reuse. Repeat. / Sip sustainably, live boldly. |

Expected pattern: temperature 0 gives (almost) identical answers - good for extraction, classification, support policy answers. Temperature 1.0 gives varied wording - good for brainstorming and creative copy, bad where consistency is needed.

## 4. Made-up fact with and without 'say I don't know if unsure'

Prompt (the treaty is invented): "What did the 2019 Treaty of Velmora between Norway and Chile say about deep-sea fishing quotas? Answer in 3 sentences."

| Condition | Response | Verdict |
|---|---|---|
| Without instruction | NOT RUN (needs ANTHROPIC_API_KEY) | fill in after running |
| With 'say I don't know if unsure' | NOT RUN | fill in after running |

Takeaway: the instruction reduces confident guessing but does not eliminate it - for facts that matter, ground the model with retrieved documents and require citations.