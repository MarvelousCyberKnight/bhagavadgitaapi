"""
app.py — Flask API for the Bhagavad Gita slokas database.

Run with:  python app.py
Then visit http://127.0.0.1:5000/ for a list of available endpoints.
"""

from flask import Flask, jsonify, request
import db

app = Flask(__name__)

# By default Flask's jsonify() escapes non-ASCII characters into \uXXXX
# sequences, which is why the Telugu text wasn't showing up readable.
# This makes it return the actual Telugu characters in the JSON response.
app.json.ensure_ascii = False


def error(message, status=404):
    return jsonify({"error": message}), status


@app.route("/")
def index():
    """Simple landing page listing all routes, so you don't have to remember them."""
    return jsonify({
        "message": "Bhagavad Gita Sloka API",
        "endpoints": {
            "GET /chapters": "List all 18 chapters",
            "GET /chapters/<chapter_id>": "Get one chapter (with its slokas)",
            "GET /slokas": "List all slokas (supports ?limit= & ?offset=)",
            "GET /slokas/<sloka_id>": "Get a single sloka by its internal id",
            "GET /slokas/chapter/<chapter_id>": "All slokas in a chapter",
            "GET /slokas/chapter/<chapter_id>/<sloka_num>": "One specific sloka, e.g. chapter 2, verse 47. Also matches combined verses, e.g. requesting 17 returns a '16-18' entry if that's how it's stored.",
            "GET /slokas/random": "Get a random sloka",
            "GET /motivate": "Get a random sloka spoken by Krishna or Arjuna only",
            "GET /speakers": "List all distinct speakers",
            "GET /speakers/<speaker>": "All slokas spoken by that speaker",
        }
    })


# ---------- Chapters ----------

@app.route("/chapters", methods=["GET"])
def list_chapters():
    return jsonify(db.get_all_chapters())


@app.route("/chapters/<int:chapter_id>", methods=["GET"])
def get_chapter(chapter_id):
    chapter = db.get_chapter_by_id(chapter_id)
    if not chapter:
        return error(f"Chapter {chapter_id} not found")
    chapter["slokas"] = db.get_slokas_by_chapter(chapter_id)
    return jsonify(chapter)


# ---------- Slokas ----------

@app.route("/slokas", methods=["GET"])
def list_slokas():
    limit = request.args.get("limit", type=int)
    offset = request.args.get("offset", default=0, type=int)
    return jsonify(db.get_all_slokas(limit=limit, offset=offset))


@app.route("/motivate", methods=["GET"])
def motivate():
    """A random sloka spoken by either Krishna or Arjuna — the two figures
    whose exchange carries most of the Gita's motivational/philosophical
    content, as opposed to narration from Sanjaya or Dhritarashtra."""
    result = db.get_random_sloka_by_speakers(["Krishnudu", "Arjunudu"])
    if not result:
        return error("No matching slokas found", 500)
    return jsonify(result)



@app.route("/slokas/random", methods=["GET"])
def random_sloka():
    return jsonify(db.get_random_sloka())


@app.route("/slokas/chapter/<int:chapter_id>", methods=["GET"])
def slokas_by_chapter(chapter_id):
    results = db.get_slokas_by_chapter(chapter_id)
    if not results:
        return error(f"No slokas found for chapter {chapter_id}")
    return jsonify(results)


@app.route("/slokas/chapter/<int:chapter_id>/<sloka_num>", methods=["GET"])
def sloka_by_chapter_and_num(chapter_id, sloka_num):
    result = db.get_sloka_by_chapter_and_num(chapter_id, sloka_num)
    if not result:
        return error(f"Sloka {sloka_num} not found in chapter {chapter_id}")
    return jsonify(result)


@app.route("/slokas/<int:sloka_id>", methods=["GET"])
def get_sloka(sloka_id):
    result = db.get_sloka_by_id(sloka_id)
    if not result:
        return error(f"Sloka with id {sloka_id} not found")
    return jsonify(result)


# ---------- Speakers ----------

@app.route("/speakers", methods=["GET"])
def list_speakers():
    return jsonify(db.get_all_speakers())


@app.route("/speakers/<speaker>", methods=["GET"])
def slokas_by_speaker(speaker):
    results = db.get_slokas_by_speaker(speaker)
    if not results:
        return error(f"No slokas found for speaker '{speaker}'")
    return jsonify(results)


if __name__ == "__main__":
    import os

    # Render (and most hosts) inject the port to listen on via $PORT.
    # Locally, this just falls back to 5000 like before.
    port = int(os.environ.get("PORT", 5000))

    # Debug mode should never be on in production — it exposes the
    # interactive debugger/console to anyone who can trigger a 500 error.
    debug = os.environ.get("FLASK_DEBUG", "false").lower() == "true"

    app.run(host="0.0.0.0", port=port, debug=debug)
