"""Task 2 - Embeddings and semantic search.
Primary backend : sentence-transformers 'all-MiniLM-L6-v2' (real neural embeddings).
Fallback backend: offline stand-in (TF-IDF + small synonym/concept lexicon) used ONLY when the model
                  cannot be downloaded (e.g. no internet). The backend used is printed and saved in the results."""
import re, csv, numpy as np

FAQS = [  # (id, department, question, answer)
 (1,"HR","How many paid leave days do I get each year?","Full-time employees get 24 paid leave days per year."),
 (2,"HR","What is the remote working policy for employees?","Employees may work remotely up to 3 days a week with manager approval."),
 (3,"HR","How do I apply for maternity or paternity leave?","Submit the leave form in the HR portal at least 30 days in advance."),
 (4,"HR","What is the notice period if I want to resign?","The notice period is 60 days for all permanent employees."),
 (5,"IT","How do I reset my password if I am locked out of my account?","Use the self-service reset page or contact the IT helpdesk."),
 (6,"IT","How do I connect to the company VPN from home?","Install the VPN client and sign in with your company ID."),
 (7,"IT","How do I request a new laptop or replacement hardware?","Raise a hardware request ticket with your manager's approval."),
 (8,"IT","Who do I contact for software installation or tool access?","Contact the IT helpdesk with the software name and business reason."),
 (9,"Payroll","On which date is my monthly pay deposited into my bank account?","Pay is deposited on the last working day of every month."),
 (10,"Payroll","How can I download my payslip?","Payslips are available in the payroll portal under Documents."),
 (11,"Payroll","How do I submit tax declaration and investment proofs?","Upload proofs in the payroll portal before 31 January."),
 (12,"Payroll","How are overtime and bonus payments calculated?","Overtime is paid at 1.5x the hourly rate; bonus follows the annual policy."),
]
QUESTIONS = [f[2] for f in FAQS]
STOP = set("i a an the is are am do does how what when where who my me we you your to of or and in on for if with can it at by from be this that".split())

def toks(text):
    out = []
    for w in re.findall(r"[a-z0-9']+", text.lower()):
        w = w.replace("'", "")
        if w in STOP: continue
        out.append(w)
    return out

# ---------- embedding backends ----------
class StandInEmbedder:
    """NOT a neural model. TF-IDF over stems + concept dimensions from a tiny hand-made synonym lexicon."""
    CONCEPTS = {
      "c_login":  "log login signin sign password locked lock access credentials authenticate reset account helpdesk",
      "c_pay":    "salary pay payday credited deposited payroll wages payment payslip",
      "c_remote": "remote home wfh hybrid telework working",
      "c_policy": "policy rules rule guidelines regulation allowed",
      "c_leave":  "leave vacation holiday maternity paternity absence",
      "c_device": "laptop hardware device computer equipment",
      "c_quit":   "resign resignation notice quit exit",
      "c_tax":    "tax declaration investment proofs",
    }
    stem = staticmethod(lambda w: re.sub(r"(ing|ed|es|s)$", "", w) if len(w) > 4 else w)
    def __init__(self, corpus):
        self.vocab = sorted({self.stem(w) for d in corpus for w in toks(d)})
        self.idx = {w:i for i,w in enumerate(self.vocab)}
        df = np.zeros(len(self.vocab))
        for d in corpus:
            for w in {self.stem(x) for x in toks(d)}: df[self.idx[w]] += 1
        self.idf = np.log((1+len(corpus))/(1+df)) + 1
        self.cmap = {self.stem(w): c for c, ws in self.CONCEPTS.items() for w in ws.split()}
        self.cnames = list(self.CONCEPTS)
    def encode(self, texts):
        M = np.zeros((len(texts), len(self.vocab) + len(self.cnames)))
        for r, t in enumerate(texts):
            for w in toks(t):
                s = self.stem(w)
                if s in self.idx: M[r, self.idx[s]] += self.idf[self.idx[s]]
                if s in self.cmap: M[r, len(self.vocab) + self.cnames.index(self.cmap[s])] += 2.0
        return M

def load_embedder():
    try:
        from sentence_transformers import SentenceTransformer
        m = SentenceTransformer("all-MiniLM-L6-v2")
        return "sentence-transformers/all-MiniLM-L6-v2", (lambda texts: np.asarray(m.encode(list(texts))))
    except Exception as e:
        emb = StandInEmbedder(QUESTIONS)
        return "OFFLINE STAND-IN (TF-IDF + synonym lexicon; not a neural model)", emb.encode

BACKEND, encode = load_embedder()
FAQ_VECS = encode(QUESTIONS)                                   # 12 x d matrix

# ---------- required functions ----------
def cosine_similarity(a, b):
    """cos(a,b) = a.b / (|a||b|), implemented by hand with numpy."""
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    na, nb = np.linalg.norm(a), np.linalg.norm(b)
    return 0.0 if na == 0 or nb == 0 else float(np.dot(a, b) / (na * nb))

def semantic_search(query, top_k=3):
    q = encode([query])[0]
    scored = sorted(((cosine_similarity(q, v), i) for i, v in enumerate(FAQ_VECS)), reverse=True)[:top_k]
    return [(round(s, 3), FAQS[i][0], FAQS[i][2]) for s, i in scored]

def keyword_search(query):
    """Exact word overlap (stop-words removed). Returns [] when no word matches."""
    q = set(toks(query))
    hits = [(len(q & set(toks(f[2]))), f) for f in FAQS]
    hits = sorted([h for h in hits if h[0] > 0], key=lambda h: -h[0])
    return [(n, f[0], f[2]) for n, f in hits]

if __name__ == "__main__":
    # sanity check of cosine_similarity
    assert abs(cosine_similarity([1,0],[1,0]) - 1) < 1e-9 and abs(cosine_similarity([1,0],[0,1])) < 1e-9
    GOLD = {"I cannot log in": 5, "when is salary credited": 9, "work from home rules": 2}
    lines = [f"Embedding backend: {BACKEND}\n", "| Query | Keyword result | Semantic result | Correct FAQ | Winner |", "|---|---|---|---|---|"]
    rows = []
    for q, gold in GOLD.items():
        kw, sem = keyword_search(q), semantic_search(q, 3)
        kw_txt = "No match" if not kw else "; ".join(f"[{i}] {t}" for n, i, t in kw[:3])
        sem_txt = "; ".join(f"[{i}] {t} ({s})" for s, i, t in sem)
        kw_ok = bool(kw) and kw[0][1] == gold; sem_ok = sem[0][1] == gold
        win = "Semantic" if sem_ok and not kw_ok else "Both" if sem_ok and kw_ok else "Keyword" if kw_ok else "Neither"
        lines.append(f"| {q} | {kw_txt} | {sem_txt} | [{gold}] | {win} |")
        rows.append([q, kw_txt, sem_txt, gold, win])
    txt = "\n".join(lines); print(txt)
    open("comparison_table.md", "w").write(txt + "\n")
    with open("comparison_table.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["Query","Keyword result","Semantic result","Correct FAQ id","Winner"]); w.writerows(rows)
