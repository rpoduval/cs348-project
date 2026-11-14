from datetime import date, timedelta

from flask import Flask, abort, redirect, render_template, request, url_for
import psycopg
from psycopg.rows import dict_row

app = Flask(__name__)


def get_conn():
    # Local "cs348" database, logged in as my Mac user (no password).
    # dict_row returns each row as a dict, so templates can write loan.title.
    return psycopg.connect("dbname=cs348", row_factory=dict_row)


def load_dropdowns(conn):
    # Dropdown options come from the database, never hard-coded.
    members = conn.execute("SELECT member_id, name FROM members ORDER BY name").fetchall()
    items = conn.execute("SELECT item_id, title FROM items ORDER BY title").fetchall()
    return members, items


def blank_to_none(value):
    # An empty form field arrives as "", which Postgres rejects for a DATE column.
    return value or None


@app.route("/")
def index():
    return redirect(url_for("list_loans"))


@app.route("/loans")
def list_loans():
    # The with block commits (or rolls back on error) and closes the connection.
    with get_conn() as conn:
        loans = conn.execute("""
            SELECT l.loan_id, i.title, m.name AS member,
                   l.checkout_date, l.due_date, l.return_date,
                   CASE WHEN l.return_date IS NOT NULL THEN 'Returned'
                        WHEN l.due_date < CURRENT_DATE  THEN 'Overdue'
                        ELSE 'Out' END AS status
            FROM loans l
            JOIN items i   ON i.item_id   = l.item_id
            JOIN members m ON m.member_id = l.member_id
            ORDER BY l.checkout_date DESC, l.loan_id DESC
        """).fetchall()
    return render_template("loans.html", loans=loans)


@app.route("/loans/new", methods=["GET", "POST"])
def new_loan():
    if request.method == "POST":
        with get_conn() as conn:
            conn.execute(
                """INSERT INTO loans (item_id, member_id, checkout_date, due_date)
                   VALUES (%s, %s, %s, %s)""",
                (request.form["item_id"], request.form["member_id"],
                 request.form["checkout_date"], request.form["due_date"]),
            )
        return redirect(url_for("list_loans"))

    with get_conn() as conn:
        members, items = load_dropdowns(conn)
    # Defaults for a new loan: checked out today, due in 14 days.
    loan = {"checkout_date": date.today(), "due_date": date.today() + timedelta(days=14)}
    return render_template("loan_form.html", loan=loan, members=members, items=items)


@app.route("/loans/<int:loan_id>/edit", methods=["GET", "POST"])
def edit_loan(loan_id):
    if request.method == "POST":
        with get_conn() as conn:
            conn.execute(
                """UPDATE loans
                   SET item_id = %s, member_id = %s, checkout_date = %s,
                       due_date = %s, return_date = %s
                   WHERE loan_id = %s""",
                (request.form["item_id"], request.form["member_id"],
                 request.form["checkout_date"], request.form["due_date"],
                 blank_to_none(request.form["return_date"]), loan_id),
            )
        return redirect(url_for("list_loans"))

    with get_conn() as conn:
        loan = conn.execute("SELECT * FROM loans WHERE loan_id = %s", (loan_id,)).fetchone()
        members, items = load_dropdowns(conn)
    if loan is None:
        abort(404)
    return render_template("loan_form.html", loan=loan, members=members, items=items)


@app.route("/loans/<int:loan_id>/delete", methods=["POST"])
def delete_loan(loan_id):
    with get_conn() as conn:
        conn.execute("DELETE FROM loans WHERE loan_id = %s", (loan_id,))
    return redirect(url_for("list_loans"))


if __name__ == "__main__":
    app.run(debug=True, port=5001)
