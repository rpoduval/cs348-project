# Club Lending Library (CS348 Project)

A database-backed web app built with Flask and PostgreSQL for CS348 (Purdue, Fall 2026): a club lending library where members borrow books, board games and gear.

**Live app:** https://cs348-library-12697.uc.r.appspot.com (Google Cloud: App Engine for the app, Cloud SQL for PostgreSQL for the database)

**Deployment:** the live version runs on App Engine (Python 3.12, gunicorn) with Cloud SQL for PostgreSQL 16. `app.py` reads the database address from the `DATABASE_URL` environment variable, set in App Engine's `app.yaml`. That file holds the database password, so it's kept out of the repo.

## Setup

Requires Python 3.12 and PostgreSQL.

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

createdb cs348
psql cs348 -f schema.sql
psql cs348 -f seed.sql

python app.py
```

Then open http://127.0.0.1:5001. (Port 5001 because macOS's AirPlay Receiver uses 5000.)

## Stage 3 notes

### SQL injection protection
- Every query in `app.py` uses psycopg placeholders (`%s` or `%(name)s`). psycopg 3 sends the SQL text and the values to PostgreSQL separately (server-side binding), so user input is always treated as a value and can never change the query. No SQL is built with f-strings or `+`.
- Extra input checks: routes take `<int:loan_id>` (anything else gets a 404), and the report filters use `type=int` (a non-number is ignored, like a blank filter). Dropdowns are not a defense on their own, because anyone can send any value with curl.

### Indexes

| Index | Queries it supports |
|---|---|
| `idx_loans_checkout_date` | Report: start/end date filter. Loans list: `ORDER BY checkout_date` |
| `idx_loans_item_id` | New loan: counting copies of an item still out. Report: loans of each item (category filter join) |
| `idx_loans_member_id` | Report: member filter |
| `idx_items_category_id` | Report: category filter |
| `idx_members_name` | Member dropdowns (loan form, report): `ORDER BY name` |
| `idx_items_title` | Item dropdown (loan form): `ORDER BY title` |
| `categories.name` UNIQUE (automatic) | Category dropdown: `ORDER BY name` |

PostgreSQL indexes primary keys and UNIQUE columns automatically, but not foreign keys, so the foreign-key columns used by joins and filters got their own indexes. With only 60 sample loans, the planner reads the whole table instead (it fits in one page); with `SET enable_seqscan = off`, `EXPLAIN` shows each index above being used.

### Transactions and isolation levels
- **New loan (checkout):** one transaction at **READ COMMITTED**. It locks the item's row with `SELECT ... FOR UPDATE`, counts the copies still out, and inserts the loan only if a copy is free. When two people check out the last copy at the same time, the second one waits for the lock. Once the first commits, the second one's count sees the new loan and the checkout is refused. READ COMMITTED is the right level here because each statement sees rows committed before it started. Under REPEATABLE READ the count would use a snapshot from before the wait, miss the other loan, and let both checkouts through (I tested this).
- **Report:** runs at **REPEATABLE READ**, so its two queries (the matching rows, then the statistics) read the same snapshot. The totals always match the table, even if someone saves a loan in between.
- **Known limitation:** editing a loan does not re-check copies (only new loans are checked).

## AI Usage

Required by the CS348 project AI policy.

### Tools used:
- Claude (Anthropic): the Claude chat app for planning, and Claude Code (an AI assistant in my terminal) for building Stages 2 and 3

### What AI helped with:
- Brainstorming project ideas and planning the project stages
- Reviewing my Stage 1 demo recording
- Git and environment setup
- Diagnosing a broken Homebrew line in my shell profile and installing PostgreSQL 16 and psycopg
- Writing `schema.sql` from my planned design (tables, keys, constraints, indexes)
- Generating the sample data in `seed.sql`
- Writing the Flask routes (`app.py`) and Jinja templates: loans list, new/edit/delete, and the report
- Testing each page and checking the report's numbers against SQL queries
- Writing a demo script for my Stage 2 video
- Stage 3: planning the work from the Stage 3 handout and rubric
- Stage 3: writing the checkout transaction (row lock and isolation level), the friendly date error messages, and the report's isolation level
- Stage 3: running `EXPLAIN` on each important query and writing which query each index supports
- Stage 3: writing test scripts for two people checking out the last copy at once (including a REPEATABLE READ comparison) and an SQL injection demo
- Stage 3: preparing the app for Google Cloud and walking me through deploying it (App Engine + Cloud SQL)
- Stage 3: simple CSS styling, and a demo script for my Stage 3 video

### How I verified or changed the output:
- Had every file explained line by line and made sure I could explain it myself
- Tested adding, editing and deleting loans and the report in the browser during a practice run
- Compared the report's statistics with my own queries in psql
- Stage 3: tested every change in the browser (last-copy message, date error messages, report)
- Stage 3: ran the concurrency tests myself in two psql windows: a second `SELECT ... FOR UPDATE` waits for the first, and the app refuses the last copy while another session holds the lock
- Stage 3: made the design decisions myself: doing the cloud extra credit, checking copies only on new loans (not edits), and keeping the styling minimal
