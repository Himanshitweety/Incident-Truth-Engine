from retrieval import get_orders_records
from loaders import load_all

def tests_for_valid_id():
    data = load_all("data")
    result = get_orders_records(data , "ORD-1001")

    assert len(result["orders"]) == 1
    assert len(result["payments"]) == 1
    assert len(result["refunds"]) == 1
    assert len(result["shipments"]) == 1
    assert len(result["support_history"]) == 1

def test_unknown_order_returns_empty_lists():
    data = load_all("data")
    result = get_orders_records(data , "ORD-999")

    
    assert (result["orders"]) == []
    assert (result["payments"]) == []
    assert (result["refunds"]) == []
    assert (result["shipments"]) == []
    assert (result["support_history"]) == []