from datetime import date, timedelta
import os

from flask import Flask, abort, redirect, render_template, request, url_for
import psycopg
from psycopg.rows import dict_row

app = Flask(__name__)

# Shown when the loans table's CHECK constraints reject the dates.
DATE_ERROR = "The due date and return date can't be before the checkout date."


def get_conn():
    # In the cloud, DATABASE_URL (set in app.yaml) says where the database is.
    # On my Mac it isn't set, so this uses the local "cs348" database (no password).
    # dict_row returns each row as a dict, so templates can write loan.title.
    return psycopg.connect(os.environ.get("DATABASE_URL", "dbname=cs348"), row_factory=dict_row)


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
        # The submitted form. type=int turns the dropdown values into numbers.
        loan = {
            "item_id": request.form.get("item_id", type=int),
            "member_id": request.form.get("member_id", type=int),
            "checkout_date": request.form["checkout_date"],
            "due_date": request.form["due_date"],
        }
        try:
            with get_conn() as conn:
                # Everything in this block is one transaction. READ COMMITTED is
                # Postgres's default; it is set here so the choice is visible.
                conn.isolation_level = psycopg.IsolationLevel.READ_COMMITTED

                # Lock this item's row. Another checkout of the same item waits
                # here until this transaction commits.
                item = conn.execute(
                    "SELECT total_copies FROM items WHERE item_id = %(item_id)s FOR UPDATE",
                    loan,
                ).fetchone()
                if item is None:
                    abort(400)

                # Copies still out. Under READ COMMITTED this count sees any loan
                # committed while we were waiting for the lock.
                out = conn.execute(
                    """SELECT COUNT(*) AS n FROM loans
                       WHERE item_id = %(item_id)s AND return_date IS NULL""",
                    loan,
                ).fetchone()["n"]

                if out < item["total_copies"]:
                    conn.execute(
                        """INSERT INTO loans (item_id, member_id, checkout_date, due_date)
                           VALUES (%(item_id)s, %(member_id)s, %(checkout_date)s, %(due_date)s)""",
                        loan,
                    )
                    return redirect(url_for("list_loans"))
            error = "Every copy of that item is checked out right now."
        except psycopg.errors.CheckViolation:
            # The table's CHECK rejected the dates; the with block rolled back.
            error = DATE_ERROR

        # Show the form again with the user's choices and the message.
        with get_conn() as conn:
            members, items = load_dropdowns(conn)
        return render_template("loan_form.html", loan=loan, members=members, items=items,
                               error=error)

    with get_conn() as conn:
        members, items = load_dropdowns(conn)
    # Defaults for a new loan: checked out today, due in 14 days.
    loan = {"checkout_date": date.today(), "due_date": date.today() + timedelta(days=14)}
    return render_template("loan_form.html", loan=loan, members=members, items=items)


@app.route("/loans/<int:loan_id>/edit", methods=["GET", "POST"])
def edit_loan(loan_id):
    if request.method == "POST":
        loan = {
            "loan_id": loan_id,
            "item_id": request.form.get("item_id", type=int),
            "member_id": request.form.get("member_id", type=int),
            "checkout_date": request.form["checkout_date"],
            "due_date": request.form["due_date"],
            "return_date": blank_to_none(request.form["return_date"]),
        }
        try:
            with get_conn() as conn:
                conn.execute(
                    """UPDATE loans
                       SET item_id = %(item_id)s, member_id = %(member_id)s,
                           checkout_date = %(checkout_date)s, due_date = %(due_date)s,
                           return_date = %(return_date)s
                       WHERE loan_id = %(loan_id)s""",
                    loan,
                )
            return redirect(url_for("list_loans"))
        except psycopg.errors.CheckViolation:
            # The table's CHECK rejected the dates; show the form again with a message.
            with get_conn() as conn:
                members, items = load_dropdowns(conn)
            return render_template("loan_form.html", loan=loan, members=members, items=items,
                                   error=DATE_ERROR)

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


@app.route("/report")
def report():
    # Filters come from the URL (?start=...&category=...). Blank means "no filter".
    # type=int turns "2" into 2, and gives None for a blank or non-number value.
    filters = {
        "start": blank_to_none(request.args.get("start")),
        "end": blank_to_none(request.args.get("end")),
        "category": request.args.get("category", type=int),
        "member": request.args.get("member", type=int),
    }
    with get_conn() as conn:
        # REPEATABLE READ: every query in this block reads the same snapshot, so the
        # stats always match the rows even if someone saves a loan in between.
        conn.isolation_level = psycopg.IsolationLevel.REPEATABLE_READ

        # Filter dropdowns come from the database, never hard-coded.
        categories = conn.execute("SELECT category_id, name FROM categories ORDER BY name").fetchall()
        members = conn.execute("SELECT member_id, name FROM members ORDER BY name").fetchall()

        # Matching rows. Each filter line is skipped when its value is NULL.
        # The ::date / ::int casts tell Postgres the type even when the value is NULL.
        rows = conn.execute("""
            SELECT i.title, c.name AS category, m.name AS member,
                   l.checkout_date, l.due_date, l.return_date,
                   CASE WHEN l.return_date IS NOT NULL THEN 'Returned'
                        WHEN l.due_date < CURRENT_DATE  THEN 'Overdue'
                        ELSE 'Out' END AS status
            FROM loans l
            JOIN items i      ON i.item_id     = l.item_id
            JOIN categories c ON c.category_id = i.category_id
            JOIN members m    ON m.member_id   = l.member_id
            WHERE (%(start)s::date   IS NULL OR l.checkout_date >= %(start)s)
              AND (%(end)s::date     IS NULL OR l.checkout_date <= %(end)s)
              AND (%(category)s::int IS NULL OR i.category_id   = %(category)s)
              AND (%(member)s::int   IS NULL OR l.member_id     = %(member)s)
            ORDER BY l.checkout_date DESC, l.loan_id DESC
        """, filters).fetchall()

        # Statistics over the same filtered loans (same WHERE as above).
        stats = conn.execute("""
            SELECT COUNT(*)                                          AS total_loans,
                   COUNT(*) FILTER (WHERE l.return_date IS NULL)     AS still_out,
                   COUNT(*) FILTER (WHERE l.return_date IS NULL
                                      AND l.due_date < CURRENT_DATE) AS overdue,
                   ROUND(100.0 * COUNT(*) FILTER (WHERE l.return_date IS NULL
                                                    AND l.due_date < CURRENT_DATE)
                         / NULLIF(COUNT(*), 0), 1)                   AS overdue_rate,
                   ROUND(AVG(l.return_date - l.checkout_date), 1)    AS avg_days_kept
            FROM loans l
            JOIN items i ON i.item_id = l.item_id
            WHERE (%(start)s::date   IS NULL OR l.checkout_date >= %(start)s)
              AND (%(end)s::date     IS NULL OR l.checkout_date <= %(end)s)
              AND (%(category)s::int IS NULL OR i.category_id   = %(category)s)
              AND (%(member)s::int   IS NULL OR l.member_id     = %(member)s)
        """, filters).fetchone()

    return render_template("report.html", filters=filters, categories=categories,
                           members=members, rows=rows, stats=stats)


if __name__ == "__main__":
    app.run(debug=True, port=5001)
