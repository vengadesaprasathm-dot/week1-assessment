# 3-Minute Presentation Script (about 400 words)

**0:00 - Problem (30 s).** "Your team answers contract questions by scrolling through 60-page PDFs. It is slow, and a missed clause can cost real money. We propose a Contract Q&A assistant."

**0:30 - Solution (60 s).** "We use retrieval-augmented generation. First we split each contract into clauses and turn them into embeddings, which are numbers that capture meaning. When someone asks 'what is the notice period?', we find the five most relevant clauses, even if the contract says 'termination upon sixty days' written notice' instead of 'notice period'. Then the language model answers only from those clauses, quotes the clause number, and says 'I don't know' if the answer is not there. A lawyer can click through to the original text in one second."

**1:30 - Proof (45 s).** "We will not ask you to trust us. We build a 100-question test set with your lawyers and measure: at least 90% correct answers, 95% correct citations, and at most 2% unsupported claims. We also ship the 'I don't know' test, because a wrong confident answer is worse than no answer. If we miss the targets, we fix retrieval before anyone relies on it."

**2:15 - Plan and risk (30 s).** "Six weeks to a pilot with two engineers and a part-time lawyer; about a cent per question. High-stakes answers stay with a human reviewer, and nothing is used for final legal advice."

**2:45 - Ask (15 s).** "Approve a pilot on 30 contracts, and nominate one lawyer to help us build the test set."

---

# Q: "Why not just ask ChatGPT?"

"For a one-off, non-sensitive document, pasting it into a chat is fine. For your business it falls short in five ways:

1. **Confidentiality.** Contracts are sensitive. A company-controlled pipeline gives us access control, no-training agreements, audit logs and data-retention settings; a staff member pasting into a personal chat gives none of that.
2. **Grounding and citations.** A general chatbot answers from its training and from whatever was pasted, and may sound sure while being wrong. Our system is forced to answer from your clauses and cite them, and refuses when the text does not contain the answer.
3. **Measured accuracy.** We can show you '92% correct on 100 lawyer-written questions'. With ad-hoc chatting nobody knows the error rate, and answers vary run to run.
4. **Scale and reliability.** Hundreds of contracts, many users, versions and amendments: a pipeline searches them all and stays current. A 60-page paste is slow, costly and tends to lose details in the middle.
5. **Workflow.** Our system plugs into your document store and permissions, and routes risky answers to a lawyer.

So the model may well be the same kind of engine as ChatGPT; what you are paying for is the retrieval, controls and evaluation around it."
