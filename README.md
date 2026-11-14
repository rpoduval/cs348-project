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

### Tools used
- Claude (Anthropic)

### What AI helped with
- Brainstorming project ideas and planning the project stages
- Reviewing my Stage 1 demo recording
- Git and environment setup

### How I verified or changed the output
- 
