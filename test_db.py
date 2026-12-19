import os
from decimal import Decimal
from database import (
    initialize_database,
    get_connection,
    add_payment,
    remove_payment,
    fetch_monthly_summaries,
    fetch_payments_for_month,
)


def reset_test_tables():
    db_name = os.getenv("DB_NAME", "")
    if not db_name.endswith("_test"):
        raise RuntimeError(
            f"Safety block: refusing to wipe '{db_name}'. Tests only run on *_test databases."
        )

    db_connection = None
    db_cursor = None
    try:
        db_connection = get_connection()
        db_cursor = db_connection.cursor()
        db_cursor.execute("TRUNCATE TABLE payments")
        db_cursor.execute("TRUNCATE TABLE monthly_summaries")
        db_connection.commit()
    finally:
        if db_cursor is not None:
            db_cursor.close()
        if db_connection is not None and db_connection.is_connected():
            db_connection.close()


def test_1_two_month_mom_rollup():
    reset_test_tables()
    add_payment("2026-11-05", 25000, "Salary", "Bank Card")
    add_payment("2026-11-20", 25000, "Salary", "Bank Card")
    add_payment("2026-12-05", 27000, "Salary", "Bank Card")
    add_payment("2026-12-20", 26000, "Salary", "Bank Card")

    summaries = fetch_monthly_summaries()
    assert len(summaries) == 2
    assert summaries[0]["month_key"] == "2026-11"
    assert summaries[0]["total_income"] == Decimal("50000.00")
    assert summaries[0]["payment_count"] == 2
    assert summaries[0]["mom_change_pct"] == Decimal("0.00")

    assert summaries[1]["month_key"] == "2026-12"
    assert summaries[1]["total_income"] == Decimal("53000.00")
    assert summaries[1]["payment_count"] == 2
    assert summaries[1]["mom_change_pct"] == Decimal("6.00")
    assert len(fetch_payments_for_month("2026-11")) == 2
    print("[PASS] Test 1: Two-month MoM rollup")


def test_2_backdated_insert_recomputes_chain():
    reset_test_tables()
    add_payment("2026-11-05", 50000, "Salary", "Bank Card")
    add_payment("2026-12-05", 53000, "Salary", "Bank Card")
    # Insert an earlier month AFTER Nov & Dec already exist
    add_payment("2026-10-15", 40000, "Salary", "Bank Card")

    summaries = fetch_monthly_summaries()
    assert [row["month_key"] for row in summaries] == ["2026-10", "2026-11", "2026-12"]
    assert summaries[0]["mom_change_pct"] == Decimal("0.00")
    assert summaries[1]["mom_change_pct"] == Decimal("25.00")
    assert summaries[2]["mom_change_pct"] == Decimal("6.00")
    print("[PASS] Test 2: Backdated payout recomputes full MoM chain")


def test_3_partial_deletion_recomputes_mom():
    reset_test_tables()
    add_payment("2026-11-05", 50000, "Salary", "Bank Card")
    add_payment("2026-12-05", 27000, "Salary", "Bank Card")
    second_dec_id = add_payment("2026-12-20", 26000, "Salary", "Bank Card")

    assert remove_payment(second_dec_id) is True

    summaries = fetch_monthly_summaries()
    assert summaries[1]["month_key"] == "2026-12"
    assert summaries[1]["total_income"] == Decimal("27000.00")
    assert summaries[1]["payment_count"] == 1
    assert summaries[1]["mom_change_pct"] == Decimal("-46.00")
    print("[PASS] Test 3: Partial deletion recalculates total and negative MoM %")


def test_4_full_month_wipe_removes_ghost_row():
    reset_test_tables()
    add_payment("2026-11-05", 50000, "Salary", "Bank Card")
    dec_id = add_payment("2026-12-05", 27000, "Salary", "Bank Card")

    assert remove_payment(dec_id) is True

    summaries = fetch_monthly_summaries()
    assert len(summaries) == 1
    assert summaries[0]["month_key"] == "2026-11"
    assert fetch_payments_for_month("2026-12") == []
    print("[PASS] Test 4: Deleting all payouts in a month removes its summary row")


def test_5_missing_id_deletion():
    reset_test_tables()
    add_payment("2026-11-05", 50000, "Salary", "Bank Card")

    assert remove_payment(99999) is False
    summaries = fetch_monthly_summaries()
    assert len(summaries) == 1
    assert summaries[0]["total_income"] == Decimal("50000.00")
    print("[PASS] Test 5: Missing ID deletion returns False without altering data")


def test_6_input_guardrails():
    reset_test_tables()
    invalid_cases = [
        ("2026-11-05", -500, "Salary", "Bank Card"),
        ("2026-11-05", 0, "Salary", "Bank Card"),
        ("2026-02-30", 10000, "Salary", "Bank Card"),
        ("2026-11-05", 10000, "   ", "Bank Card"),
        ("2026-11-05", 10000, "Salary", ""),
    ]

    for bad_date, bad_amount, bad_source, bad_method in invalid_cases:
        try:
            add_payment(bad_date, bad_amount, bad_source, bad_method)
            raise AssertionError(f"Expected ValueError for {(bad_date, bad_amount, bad_source, bad_method)}")
        except ValueError:
            pass

    assert fetch_monthly_summaries() == []
    print("[PASS] Test 6: Invalid amounts, dates, and blank labels blocked cleanly")


if __name__ == "__main__":
    initialize_database()
    test_1_two_month_mom_rollup()
    test_2_backdated_insert_recomputes_chain()
    test_3_partial_deletion_recomputes_mom()
    test_4_full_month_wipe_removes_ghost_row()
    test_5_missing_id_deletion()
    test_6_input_guardrails()
    print("\nAll 6 database tests passed cleanly!")
