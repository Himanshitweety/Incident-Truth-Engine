from cleaner import clean_status, clean_amount, clean_date, check_ids, Allowed_statuses

ORDER_STATUSES = Allowed_statuses["order_status"]

def test_status_messy_but_safe_is_cleaned():
    result = clean_status("  delivered ", ORDER_STATUSES)
    assert result["clean"] == "Delivered"
    assert result["flag"] is None
    assert result["original"] == "  delivered "    

def test_status_typo_is_flagged_not_guessed():
    result = clean_status("Delivred", ORDER_STATUSES)
    assert result["clean"] is None
    assert result["flag"] is not None

def test_status_blank_is_flagged():
    result = clean_status("", ORDER_STATUSES)
    assert result["clean"] is None
    assert result["flag"] is not None

def test_status_negative_amount_is_flagged():
    result = clean_amount("-15.75")
    assert result["clean"] is None
    assert result["flag"] is not None

def test_amount_is_in_words():
    result = clean_amount("abc")
    assert result["clean"] is None
    assert result["flag"] is not None

def test_date_is_kept():
    result = clean_date("2026-09-24")
    assert result["clean"] == "2026-09-24"
    assert result["flag"] is None

def test_date_is_in_text():
    result = clean_date("yesterday")
    assert result["clean"] is None
    assert result["flag"] is not None

def test_payment_ids_duplicate_and_missing_are_flagged():
    rows = [
        {"payment_id": "PAY-1"},
        {"payment_id": "PAY-2"},
        {"payment_id": "PAY-1 "},
        {"payment_id": ""},
    ]
    flags = check_ids(rows, "payment_id")

    assert len(flags) == 2
    assert flags[0]["line"] is 4
    assert flags[1]["line"] is 5

def test_clean_amount_is_nan():
    result = clean_amount("nan")
    assert result["clean"] is None
    assert result["flag"] is not None

def test_clean_amount_is_inf():
    result = clean_amount("inf")
    assert result["clean"] is None
    assert result["flag"] is not None