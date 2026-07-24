# Bhagavad Gita Sloka API

A REST API serving the complete Bhagavad Gita — all 18 chapters and 640
slokas — in Telugu, with meanings and the speaker of each verse
(Krishna, Arjuna, Sanjaya, or Dhritarashtra).

Built with **Flask** and a bundled **SQLite** database, deployed for free
on **Render**.

## What's in the data

- **18 chapters** — `chapter_id`, `chapter_name`
- **640 slokas** — original Telugu verse, its Telugu meaning, the chapter
  and verse number, and who's speaking

Some verses are grouped together in the source text (e.g. verses 16–18
of Chapter 1 are recorded as one combined entry, `"16-18"`). The API
understands this — asking for any individual verse number within that
range still returns the right entry.

## API Reference

| Method | Path | Description |
|---|---|---|
| GET | `/chapters` | All 18 chapters |
| GET | `/chapters/<chapter_id>` | One chapter + all its slokas |
| GET | `/slokas` | All slokas (`?limit=10&offset=0` to page through them) |
| GET | `/slokas/<sloka_id>` | One sloka by internal id |
| GET | `/slokas/chapter/<chapter_id>` | All slokas in a given chapter |
| GET | `/slokas/chapter/<chapter_id>/<sloka_num>` | One specific verse, e.g. chapter 2 verse 47. Also resolves combined verses — requesting verse `17` returns the `16-18` entry if that's how it's grouped |
| GET | `/slokas/random` | A random sloka, any speaker |
| GET | `/motivate` | A random sloka spoken by **Krishna or Arjuna only** — good for a daily quote/motivation use case |
| GET | `/speakers` | List of distinct speakers |
| GET | `/speakers/<speaker>` | All slokas said by that speaker |

### Example

```
GET https://bhagavadgitaapi.onrender.com/slokas/chapter/2/47
```
Returns the well-known "karmanye vadhikaraste" verse — Chapter 2, Verse 47.

## Tech stack

- Python 3 + Flask
- SQLite (`slokas.db`, read-only, bundled directly in the repo)
- Gunicorn as the production WSGI server
- Deployed on [Render](https://render.com)'s free tier

## Running it locally

```bash
pip install -r requirements.txt
python app.py
```

Visit `http://127.0.0.1:5000/` for a live list of all routes.

## Deployment notes

This is deployed on Render's free tier, which means:
- The service spins down after periods of inactivity and takes ~30–60
  seconds to wake up on the next request — expected, not a bug.
- Every push to `main` triggers an automatic redeploy.
- Since the API only *reads* from `slokas.db` and never writes to it,
  no external database or persistent disk is needed — the DB file just
  ships as part of the repo.

## Project structure

```
├── app.py            # Flask routes
├── db.py             # All SQLite queries
├── slokas.db          # The data — 18 chapters, 640 slokas
├── requirements.txt
├── Procfile           # Start command for Render (gunicorn)
└── README.md
```
