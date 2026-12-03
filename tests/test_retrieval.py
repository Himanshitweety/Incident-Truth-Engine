from retrieval import get_orders_records
from loaders import load_all

def tests_for_valid_id():
    data = load_all("data")
    result = get_orders_records(data , "ORD-1001")

    assert len(result["orders"]["rows"]) == 1
    assert len(result["payments"]["rows"]) == 1
    assert len(result["refunds"]["rows"]) == 1
    assert len(result["shipments"]["rows"]) == 1
    assert len(result["support_history"]["rows"]) == 1

def test_unknown_order_returns_empty_lists():
    data = load_all("data")
    result = get_orders_records(data , "ORD-999")

    
    assert (result["orders"]["rows"]) == []
    assert (result["payments"]["rows"]) == []
    assert (result["refunds"]["rows"]) == []
    assert (result["shipments"]["rows"]) == []
    assert (result["support_history"]["rows"]) == []

def test_broken_source_reports_problem():
    fake_data = {
        "refunds": {"rows": [], "problems": ["file not found : data/refunds.csv"]},
    }
    result = get_orders_records(fake_data, "ORD-1001")
    assert (result["refunds"]["rows"]) == []
    assert (result["refunds"]["problems"]) != []
     