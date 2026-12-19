import os
from datetime import date
from decimal import Decimal
from dotenv import load_dotenv
from flask import Flask, flash, jsonify, redirect, render_template, request, url_for
from database import (
    initialize_database,
    add_payment,
    remove_payment,
    fetch_monthly_summaries,
    fetch_payments_for_month,
)

load_dotenv(override=True)

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "dev-fallback-secret")

initialize_database()


@app.route("/", methods=["GET"])
def index():
    summaries = fetch_monthly_summaries()
    available_months = [row["month_key"] for row in summaries]

    requested_month = request.args.get("month")
    if requested_month in available_months:
        selected_month = requested_month
    elif available_months:
        selected_month = available_months[-1]
    else:
        selected_month = None

    payments = fetch_payments_for_month(selected_month) if selected_month else []

    total_income_all = sum((row["total_income"] for row in summaries), Decimal("0.00"))
    total_payouts_all = sum(row["payment_count"] for row in summaries)
    latest_summary = summaries[-1] if summaries else None

    return render_template(
        "index.html",
        summaries=summaries,
        selected_month=selected_month,
        payments=payments,
        total_income_all=total_income_all,
        total_payouts_all=total_payouts_all,
        latest_summary=latest_summary,
        today=date.today().isoformat(),
    )


@app.route("/payments/add", methods=["POST"])
def create_payment():
    payment_date = request.form.get("payment_date", "").strip()
    amount = request.form.get("amount", "").strip()
    source_label = request.form.get("source_label", "").strip()
    payment_method = request.form.get("payment_method", "").strip()

    try:
        new_id = add_payment(payment_date, amount, source_label, payment_method)
        flash(f"Logged payout #{new_id} cleanly.", "success")
        return redirect(url_for("index", month=payment_date[:7]))
    except ValueError as err:
        flash(str(err), "error")
        return redirect(url_for("index"))
    except Exception:
        flash("Database error while saving payout.", "error")
        return redirect(url_for("index"))


@app.route("/payments/<int:payment_id>/delete", methods=["POST"])
def delete_payment(payment_id):
    month_key = request.form.get("month_key")
    try:
        deleted = remove_payment(payment_id)
        if deleted:
            flash(f"Deleted payout #{payment_id} and recomputed summaries.", "success")
        else:
            flash(f"Payout #{payment_id} was not found.", "error")
    except Exception:
        flash("Database error while deleting payout.", "error")

    if month_key:
        return redirect(url_for("index", month=month_key))
    return redirect(url_for("index"))


@app.route("/api/summaries", methods=["GET"])
def api_summaries():
    summaries = fetch_monthly_summaries()
    payload = [
        {
            "month_key": row["month_key"],
            "total_income": f"{row['total_income']:.2f}",
            "payment_count": row["payment_count"],
            "mom_change_pct": f"{row['mom_change_pct']:.2f}",
            "updated_at": row["updated_at"].isoformat(),
        }
        for row in summaries
    ]
    return jsonify(payload)


if __name__ == "__main__":
    app.run(debug=True)
