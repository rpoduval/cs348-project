from flask import Flask, redirect, render_template, url_for
import psycopg
from psycopg.rows import dict_row

app = Flask(__name__)


def get_conn():
    # Local "cs348" database, logged in as my Mac user (no password).
    # dict_row returns each row as a dict, so templates can write loan.title.
    return psycopg.connect("dbname=cs348", row_factory=dict_row)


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


if __name__ == "__main__":
    app.run(debug=True, port=5001)
