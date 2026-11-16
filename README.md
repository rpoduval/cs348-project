# CS348 Project

A database-backed web app built with Flask and PostgreSQL for CS348 (Purdue, Fall 2026).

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

## AI Usage

Required by the CS348 project AI policy. Keep this updated as the project goes.

### Tools used:
- Claude (Anthropic): the Claude chat app for planning, and Claude Code (an AI assistant in my terminal) for the Stage 2 build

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

### How I verified or changed the output:
- Had every file explained line by line and made sure I could explain it myself
- Tested adding, editing and deleting loans and the report in the browser during a practice run
- Compared the report's statistics with my own queries in psql
