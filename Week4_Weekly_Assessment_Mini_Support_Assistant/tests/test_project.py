from fastapi.testclient import TestClient
from src.api import app
from src.task1_classifier import classify_ticket, load_golden
from src.task2_extraction import TicketInfo, extract_ticket
from src.task3_tools import get_customer, get_order_status, dispatch_tool, answer_tool_question
from src.task4_rag import answer_question, build_chunks

client=TestClient(app)

def test_golden_dataset_has_12_examples():
    assert len(load_golden()) == 12

def test_classifier_returns_valid_category():
    result=classify_ticket("I was charged twice for my subscription.", "v2")
    assert result["category"] in {"Billing","Technical","Account"}

def test_ticket_extraction_validates_schema():
    result=extract_ticket("Ravi Kumar says invoice charged twice for SupportDesk Pro.")
    assert result["success"] is True
    assert TicketInfo.model_validate(result["data"])

def test_customer_2_is_premium():
    assert get_customer("2")["plan"] == "Premium"

def test_order_1042_status():
    assert get_order_status("1042")["status"] == "Out for delivery"

def test_unknown_customer_and_order_are_safe():
    assert "error" in get_customer("999")
    assert "error" in get_order_status("999")

def test_unknown_tool_is_safe():
    assert "error" in dispatch_tool("delete_everything", {})

def test_two_tools_can_be_called_for_one_question():
    result=answer_tool_question("Which plan is customer 2 on and where is order 1042?")
    assert len(result["tool_calls"]) == 2
    assert "Premium" in result["answer"]
    assert "out for delivery" in result["answer"]

def test_rag_chunks_have_page_metadata():
    chunks=build_chunks()
    assert chunks
    assert all(isinstance(c["page"], int) for c in chunks)

def test_rag_answer_has_sources_or_does_not_know():
    result=answer_question("What are the default business hours?")
    assert result["answer"]
    assert result["sources"]

def test_unanswerable_question_fails_closed():
    result=answer_question("What is the annual enterprise contract price?")
    assert result["answer"] == "I don't know."
