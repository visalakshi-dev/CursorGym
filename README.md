# VoltForge Athletics

A complete marketing site for **VoltForge Athletics**, a Brooklyn strength and performance gym. Flask serves a single long-scroll page. SQLite stores trainers, class times, and membership inquiries. The database file is created and seeded automatically on first launch.

## Run

```bash
pip install -r requirements.txt
python app.py
```

On Windows, if `python` is not on PATH, use the launcher instead:

```bash
py -3 -m pip install -r requirements.txt
py -3 app.py
```

Then open **http://127.0.0.1:5000/**

No environment variables, no database server, and no manual migrations. `voltforge.db` appears next to `app.py` the first time the app starts.

## What uses the database

- **trainers** — coach cards on the Trainers section
- **classes** — weekly timetable (filterable by day)
- **inquiries** — Join form submissions (`POST /api/inquire`)

## Stack

- Python + Flask
- SQLite via the standard library
- HTML / CSS / JavaScript
- GSAP + ScrollTrigger and Three.js from CDN
