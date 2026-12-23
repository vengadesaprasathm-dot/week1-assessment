import json
from .config import DATA_DIR, ROOT
from .task4_rag import answer_question

if __name__ == "__main__":
    questions=json.loads((DATA_DIR/"rag_questions.json").read_text(encoding="utf-8"))
    results={"answerable":[],"unanswerable":[]}
    for group in ("answerable","unanswerable"):
        for item in questions[group]:
            question=item["question"] if isinstance(item,dict) else item
            result=answer_question(question)
            results[group].append({"question":question, **result})
            print(f"[{group}] {question}\n  {result['answer']} | sources={result['sources']}")
    (ROOT/"outputs"/"rag_test_results.json").write_text(json.dumps(results,indent=2),encoding="utf-8")
