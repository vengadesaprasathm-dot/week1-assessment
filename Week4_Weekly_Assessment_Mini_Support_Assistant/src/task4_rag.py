import hashlib, json, re
from pathlib import Path
from pypdf import PdfReader
try:
    from langchain_text_splitters import RecursiveCharacterTextSplitter
except ImportError:  # Lightweight fallback for environments before requirements are installed.
    class RecursiveCharacterTextSplitter:
        def __init__(self, chunk_size=512, chunk_overlap=50):
            self.chunk_size=chunk_size
            self.chunk_overlap=chunk_overlap
        def split_text(self, text):
            words=text.split()
            chunks=[]
            current=[]
            for word in words:
                current.append(word)
                if len(" ".join(current)) >= self.chunk_size:
                    chunks.append(" ".join(current))
                    overlap=" ".join(current)[-self.chunk_overlap:]
                    current=overlap.split()
            if current:
                chunks.append(" ".join(current))
            return chunks
from .config import DATA_DIR, CHROMA_DIR
from .llm import chat_text

COLLECTION = "supportdesk_manual"

def _hash_embedding(text: str, dims: int = 384) -> list[float]:
    # Lightweight deterministic embedding for offline reproducibility.
    vec=[0.0]*dims
    for token in re.findall(r"[a-z0-9]+", text.lower()):
        h=int(hashlib.sha256(token.encode()).hexdigest()[:8],16)
        vec[h % dims] += 1.0 if (h >> 8) & 1 else -1.0
    norm=sum(x*x for x in vec) ** 0.5 or 1.0
    return [x/norm for x in vec]

def load_manual_pages():
    reader=PdfReader(str(DATA_DIR/"supportdesk_pro_manual.pdf"))
    return [{"page":i+1, "text":page.extract_text() or ""} for i,page in enumerate(reader.pages)]

def build_chunks():
    splitter=RecursiveCharacterTextSplitter(chunk_size=512, chunk_overlap=50)
    chunks=[]
    for page in load_manual_pages():
        for part in splitter.split_text(page["text"]):
            if part.strip():
                chunks.append({"text":part, "page":page["page"]})
    return chunks

def _get_collection():
    import chromadb
    CHROMA_DIR.mkdir(parents=True, exist_ok=True)
    client=chromadb.PersistentClient(path=str(CHROMA_DIR))
    return client, client.get_or_create_collection(name=COLLECTION, metadata={"hnsw:space":"cosine"})

def index_manual():
    chunks=build_chunks()
    try:
        client, collection=_get_collection()
        existing=collection.get()
        if existing.get("ids"):
            collection.delete(ids=existing["ids"])
        collection.add(
            ids=[f"manual-{i}" for i in range(len(chunks))],
            documents=[c["text"] for c in chunks],
            metadatas=[{"page":c["page"]} for c in chunks],
            embeddings=[_hash_embedding(c["text"]) for c in chunks],
        )
        backend="chroma"
    except Exception as exc:
        # Keep API usable if Chroma cannot initialize; retrieval uses same local chunks.
        backend=f"local-fallback: {type(exc).__name__}"
    return {"chunks":len(chunks), "backend":backend}

def retrieve(question: str, k: int = 3):
    chunks=build_chunks()
    try:
        _, collection=_get_collection()
        if collection.count() == 0:
            index_manual()
        result=collection.query(query_embeddings=[_hash_embedding(question)], n_results=min(k, collection.count()))
        docs=result.get("documents", [[]])[0]
        metas=result.get("metadatas", [[]])[0]
        return [{"text":d,"page":m.get("page")} for d,m in zip(docs,metas)]
    except Exception:
        q=set(re.findall(r"[a-z0-9]+",question.lower()))
        ranked=[]
        for c in chunks:
            words=set(re.findall(r"[a-z0-9]+",c["text"].lower()))
            score=len(q & words)
            ranked.append((score,c))
        ranked.sort(key=lambda x:x[0], reverse=True)
        return [c for score,c in ranked[:k] if score>0]

def answer_question(question: str) -> dict:
    docs=retrieve(question,3)
    context="\n".join(f"[Page {d['page']}] {d['text']}" for d in docs)
    if not docs:
        return {"answer":"I don't know.", "sources":[], "mode":"offline"}
    answer=chat_text(
        "Answer only using the supplied manual context. If the answer is not explicitly supported, reply exactly: I don't know. "
        "Cite no unsupported facts.",
        f"Context:\n{context}\n\nQuestion: {question}",
    )
    if answer is None:
        # Offline mode: only answer when a retrieved sentence has clear lexical overlap.
        stop={"what","are","the","is","a","an","how","can","i","do","does","which","where","when","to","for","of","in","on","and","my","me","have","has","supportdesk","pro"}
        qwords=set(re.findall(r"[a-z0-9]+",question.lower())) - stop
        relevant=[]
        for d in docs:
            dwords=set(re.findall(r"[a-z0-9]+",d["text"].lower()))
            overlap=qwords & dwords
            # Require substantial coverage of the query's meaningful terms; one coincidental
            # word (e.g. "price") is not evidence that the manual answers the question.
            if len(overlap) >= 2 and len(overlap)/max(1,len(qwords)) >= 0.60:
                relevant.append(d)
        if not relevant:
            answer="I don't know."
        else:
            # Keep this transparent and extractive: return the supporting manual passage.
            answer=relevant[0]["text"]
        mode="offline"
    else:
        mode="openai"
        # Guard against accidental unsupported answer: if the model returns a confident
        # answer but no context match, fail closed.
        if answer.strip().lower() != "i don't know." and not any(
            len(set(re.findall(r"[a-z0-9]+",answer.lower())) & set(re.findall(r"[a-z0-9]+",d["text"].lower()))) >= 3 for d in docs
        ):
            answer="I don't know."
    return {"answer":answer.strip(), "sources":sorted({d["page"] for d in docs}), "mode":mode, "retrieved_chunks":len(docs)}
