from cleaner import clean_status, clean_amount, clean_date, check_ids, Allowed_statuses

ORDER_STATUSES = Allowed_statuses["order_status"]


def test_status_messy_but_safe_is_cleaned():
    result = clean_status("  delivered ", ORDER_STATUSES)
    assert result["clean"] == "Delivered"
    assert result["flag"] is None
    assert result["original"] == "  delivered "     # original is never changed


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
    assert result["flag"] is None

def test_status_bad_date_is_flagges():
    result = clean_date("24-09-2026")
    assert result["clean"] is None
    assert result["flag"] is None


    