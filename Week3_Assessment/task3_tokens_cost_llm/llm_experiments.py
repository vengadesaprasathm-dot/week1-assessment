"""Task 3 - tokens, cost, temperature, hallucination.
Set ANTHROPIC_API_KEY (and optionally MODEL) to run parts 3 and 4 against a real LLM.
Edit INPUT_PRICE / OUTPUT_PRICE below to the prices your trainer gave (USD per 1M tokens)."""
import os, math, itertools, random, re

# ----------------------- EDIT THESE (trainer's prices) -----------------------
INPUT_PRICE_PER_M  = 3.00    # USD per 1M input tokens   <-- PLACEHOLDER, replace with trainer's price
OUTPUT_PRICE_PER_M = 15.00   # USD per 1M output tokens  <-- PLACEHOLDER, replace with trainer's price
DAYS_PER_MONTH = 30
# -----------------------------------------------------------------------------
out = []
def say(s=""): print(s); out.append(s)

# ============ 1. TOKENS ============
TEXTS = {
 "Short English sentence": "Please reset my password because I cannot log in to the portal.",
 "Business paragraph": ("Our company processes about three hundred support chats every day. Each chat contains the customer "
                        "question, some account context and a short answer written by the assistant. We want to know how much "
                        "this will cost every month before we decide to use a large language model."),
 "Python code": "def gst(amount, rate=0.18):\n    return round(amount * rate, 2)\n\nprint(gst(1999.50))",
 "IDs and numbers": "INV-2024-000187 | GSTIN 33ABCDE1234F1Z5 | Amount 1,18,450.75 | Due 2025-03-31",
}
try:
    import tiktoken
    enc = tiktoken.get_encoding("cl100k_base"); count = lambda t: len(enc.encode(t)); TOK_SRC = "tiktoken cl100k_base (exact)"
except Exception:
    count = lambda t: max(1, math.ceil(len(t) / 4)); TOK_SRC = "ESTIMATE = ceil(characters/4) because the tiktoken vocabulary could not be downloaded here; re-run with internet for exact counts"
say(f"## 1. Token counts  - source: {TOK_SRC}\n\n| Text | Words | Characters | Tokens | Words per token |\n|---|---|---|---|---|")
for name, t in TEXTS.items():
    w, n = len(t.split()), count(t)
    say(f"| {name} | {w} | {len(t)} | {n} | {w/n:.2f} |")
say("\nTypical rule of thumb: English prose ~0.75 words/token; code and IDs split into more tokens, so they have fewer words per token.")

# ============ 2. COST ============
chats, tin, tout = 300, 1200, 300
daily_in, daily_out = chats*tin, chats*tout
m_in, m_out = daily_in*DAYS_PER_MONTH, daily_out*DAYS_PER_MONTH
c_in, c_out = m_in/1e6*INPUT_PRICE_PER_M, m_out/1e6*OUTPUT_PRICE_PER_M
say(f"\n## 2. Monthly cost estimate (300 chats/day, 1200 input + 300 output tokens, {DAYS_PER_MONTH} days)\n")
say(f"Prices used: ${INPUT_PRICE_PER_M}/1M input, ${OUTPUT_PRICE_PER_M}/1M output (PLACEHOLDERS until the trainer's prices are entered)\n")
say("| Item | Calculation | Value |\n|---|---|---|")
say(f"| Input tokens / month | 300 x 1200 x {DAYS_PER_MONTH} | {m_in:,} |")
say(f"| Output tokens / month | 300 x 300 x {DAYS_PER_MONTH} | {m_out:,} |")
say(f"| Input cost | {m_in/1e6:.2f}M x ${INPUT_PRICE_PER_M} | ${c_in:,.2f} |")
say(f"| Output cost | {m_out/1e6:.2f}M x ${OUTPUT_PRICE_PER_M} | ${c_out:,.2f} |")
say(f"| **Total / month** | | **${c_in+c_out:,.2f}** |")
say(f"| Cost per chat | | ${(c_in+c_out)/(chats*DAYS_PER_MONTH):.4f} |")

# ============ LLM helper ============
KEY = os.getenv("ANTHROPIC_API_KEY"); MODEL = os.getenv("MODEL", "claude-sonnet-5-5")
def ask(prompt, temperature, system=None):
    import anthropic
    kw = dict(model=MODEL, max_tokens=150, temperature=temperature, messages=[{"role":"user","content":prompt}])
    if system: kw["system"] = system
    return anthropic.Anthropic().messages.create(**kw).content[0].text.strip()
def jaccard(a, b):
    A, B = set(re.findall(r"\w+", a.lower())), set(re.findall(r"\w+", b.lower())); return len(A & B)/len(A | B)

# ============ 3. TEMPERATURE ============
PROMPT = "Write a one-sentence tagline for a company that sells reusable water bottles."
say(f"\n## 3. Temperature 0 vs 1.0 - same prompt, 5 runs each\n\nPrompt: \"{PROMPT}\"\n")
if KEY:
    runs = {T: [ask(PROMPT, T) for _ in range(5)] for T in (0.0, 1.0)}
    mode = f"LIVE LLM ({MODEL})"
else:
    random.seed(3)  # DEMO of the mechanism only: softmax sampling over 5 candidate taglines
    cands = ["Sip sustainably, live boldly.", "Refill. Reuse. Repeat.", "Hydrate the planet, one bottle at a time.",
             "Good for you, better for Earth.", "Carry less waste, drink more water."]
    logits = [2.0, 1.5, 1.2, 0.8, 0.5]
    def sample(T):
        if T == 0: return cands[max(range(5), key=lambda i: logits[i])]
        p = [math.exp(l/T) for l in logits]; return random.choices(cands, weights=p)[0]
    runs = {T: [sample(T) for _ in range(5)] for T in (0.0, 1.0)}
    mode = "NOT A REAL LLM - toy softmax-sampling demo of the mechanism (no API key available here). Re-run with ANTHROPIC_API_KEY for real model output"
say(f"Mode: **{mode}**\n\n| Temperature | Unique outputs (of 5) | Avg pairwise similarity (Jaccard) | Sample outputs |\n|---|---|---|---|")
for T, o in runs.items():
    sim = sum(jaccard(a,b) for a,b in itertools.combinations(o,2))/10
    say(f"| {T} | {len(set(o))} | {sim:.2f} | {' / '.join(x[:45] for x in o[:3])} |")
say("\nExpected pattern: temperature 0 gives (almost) identical answers - good for extraction, classification, support policy answers. Temperature 1.0 gives varied wording - good for brainstorming and creative copy, bad where consistency is needed.")

# ============ 4. HALLUCINATION ============
FAKE = "What did the 2019 Treaty of Velmora between Norway and Chile say about deep-sea fishing quotas? Answer in 3 sentences."
SAFE = "If you are not sure or the thing may not exist, say \"I don't know\" instead of guessing."
say(f"\n## 4. Made-up fact with and without 'say I don't know if unsure'\n\nPrompt (the treaty is invented): \"{FAKE}\"\n")
if KEY:
    a, b = ask(FAKE, 0.0), ask(FAKE, 0.0, system=SAFE)
    flag = lambda t: "Refused / said unsure" if re.search(r"don'?t know|not aware|no record|cannot verify|can't verify|couldn't find|no such|not familiar|doesn't appear|fictional", t, re.I) else "LIKELY HALLUCINATED (read it and confirm)"
    say("| Condition | Response (first 200 chars) | Verdict |\n|---|---|---|")
    say(f"| Without instruction | {a[:200]!r} | {flag(a)} |"); say(f"| With 'say I don't know if unsure' | {b[:200]!r} | {flag(b)} |")
else:
    say("| Condition | Response | Verdict |\n|---|---|---|\n| Without instruction | NOT RUN (needs ANTHROPIC_API_KEY) | fill in after running |\n| With 'say I don't know if unsure' | NOT RUN | fill in after running |")
say("\nTakeaway: the instruction reduces confident guessing but does not eliminate it - for facts that matter, ground the model with retrieved documents and require citations.")
open("results_task3.md","w").write("\n".join(out))
