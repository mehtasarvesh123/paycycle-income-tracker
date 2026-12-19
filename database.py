import os
from datetime import datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from dotenv import load_dotenv
import mysql.connector

load_dotenv(override=True)


def get_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME"),
        autocommit=False,
    )


def initialize_database():
    db_connection = None
    db_cursor = None

    try:
        db_connection = get_connection()
        db_cursor = db_connection.cursor()

        db_cursor.execute("""
            CREATE TABLE IF NOT EXISTS payments (
                payment_id INT AUTO_INCREMENT PRIMARY KEY,
                payment_date DATE NOT NULL,
                month_key CHAR(7) NOT NULL,
                amount DECIMAL(12, 2) NOT NULL,
                source_label VARCHAR(50) NOT NULL,
                payment_method VARCHAR(50) NOT NULL,
                created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                CONSTRAINT chk_positive_amount CHECK (amount > 0)
            )
        """)

        db_cursor.execute("""
            CREATE TABLE IF NOT EXISTS monthly_summaries (
                month_key CHAR(7) PRIMARY KEY,
                total_income DECIMAL(12, 2) NOT NULL,
                payment_count INT NOT NULL,
                mom_change_pct DECIMAL(7, 2) NOT NULL DEFAULT 0.00,
                updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)

        db_connection.commit()
    finally:
        if db_cursor is not None:
            db_cursor.close()
        if db_connection is not None and db_connection.is_connected():
            db_connection.close()


def rebuild_monthly_summaries(db_cursor):
    db_cursor.execute("DELETE FROM monthly_summaries")

    db_cursor.execute("""
        SELECT
            month_key,
            SUM(amount) AS total_income,
            COUNT(*) AS payment_count
        FROM payments
        GROUP BY month_key
        ORDER BY month_key ASC
    """)
    monthly_rows = db_cursor.fetchall()

    previous_income = None

    for month_key, total_income, payment_count in monthly_rows:
        if previous_income is None:
            mom_change_pct = Decimal("0.00")
        else:
            raw_change = ((total_income - previous_income) / previous_income) * Decimal("100")
            mom_change_pct = raw_change.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

        db_cursor.execute(
            """
            INSERT INTO monthly_summaries (month_key, total_income, payment_count, mom_change_pct)
            VALUES (%s, %s, %s, %s)
            """,
            (month_key, total_income, payment_count, mom_change_pct),
        )

        previous_income = total_income


def add_payment(payment_date, amount, source_label, payment_method):
    parsed_date = datetime.strptime(payment_date, "%Y-%m-%d")
    normalized_date = parsed_date.strftime("%Y-%m-%d")
    month_key = parsed_date.strftime("%Y-%m")

    try:
        amount_decimal = Decimal(str(amount)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    except InvalidOperation:
        raise ValueError("Payment amount must be a valid number.")

    if amount_decimal <= 0:
        raise ValueError("Payment amount must be greater than zero.")

    clean_source = str(source_label).strip()
    clean_method = str(payment_method).strip()

    if not clean_source:
        raise ValueError("Source label cannot be empty.")
    if not clean_method:
        raise ValueError("Payment method cannot be empty.")

    db_connection = None
    db_cursor = None

    try:
        db_connection = get_connection()
        db_cursor = db_connection.cursor()

        db_cursor.execute(
            """
            INSERT INTO payments (payment_date, month_key, amount, source_label, payment_method)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (normalized_date, month_key, amount_decimal, clean_source, clean_method),
        )
        new_payment_id = db_cursor.lastrowid

        rebuild_monthly_summaries(db_cursor)
        db_connection.commit()
        return new_payment_id
    except Exception:
        if db_connection is not None and db_connection.is_connected():
            db_connection.rollback()
        raise
    finally:
        if db_cursor is not None:
            db_cursor.close()
        if db_connection is not None and db_connection.is_connected():
            db_connection.close()


def remove_payment(payment_id):
    db_connection = None
    db_cursor = None

    try:
        db_connection = get_connection()
        db_cursor = db_connection.cursor()

        db_cursor.execute(
            "DELETE FROM payments WHERE payment_id = %s",
            (payment_id,),
        )

        if db_cursor.rowcount == 0:
            db_connection.rollback()
            return False

        rebuild_monthly_summaries(db_cursor)
        db_connection.commit()
        return True
    except Exception:
        if db_connection is not None and db_connection.is_connected():
            db_connection.rollback()
        raise
    finally:
        if db_cursor is not None:
            db_cursor.close()
        if db_connection is not None and db_connection.is_connected():
            db_connection.close()


def fetch_monthly_summaries():
    db_connection = None
    db_cursor = None

    try:
        db_connection = get_connection()
        db_cursor = db_connection.cursor(dictionary=True)

        db_cursor.execute("""
            SELECT
                month_key,
                total_income,
                payment_count,
                mom_change_pct,
                updated_at
            FROM monthly_summaries
            ORDER BY month_key ASC
        """)
        return db_cursor.fetchall()
    finally:
        if db_cursor is not None:
            db_cursor.close()
        if db_connection is not None and db_connection.is_connected():
            db_connection.close()


def fetch_payments_for_month(month_key):
    db_connection = None
    db_cursor = None

    try:
        db_connection = get_connection()
        db_cursor = db_connection.cursor(dictionary=True)

        db_cursor.execute(
            """
            SELECT
                payment_id,
                payment_date,
                month_key,
                amount,
                source_label,
                payment_method,
                created_at
            FROM payments
            WHERE month_key = %s
            ORDER BY payment_date ASC, payment_id ASC
            """,
            (month_key,),
        )
        return db_cursor.fetchall()
    finally:
        if db_cursor is not None:
            db_cursor.close()
        if db_connection is not None and db_connection.is_connected():
            db_connection.close()

