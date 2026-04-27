import json
import random
from flask import Flask, jsonify, render_template

# --- App Setup ---
# Flask looks for HTML files in a folder called "templates"
# and static files (CSS, JS, images) in a folder called "static"
app = Flask(__name__)

# --- Load Player Data ---
# We load the JSON file ONCE when the server starts, not on every request.
# This is efficient — reading from disk is slow, memory is fast.
with open("data/players.json", "r", encoding="utf-8") as f:
    PLAYERS = json.load(f)


# ─────────────────────────────────────────────────────────
#  ROUTE 1: Serve the HTML Page
#  URL: GET /
#  What it does: When a browser visits the root URL, Flask
#  renders index.html from the /templates folder and sends
#  it as an HTML response. This is the ONLY page in our app.
# ─────────────────────────────────────────────────────────
@app.route("/")
def index():
    return render_template("index.html")


# ─────────────────────────────────────────────────────────
#  ROUTE 2: The API Endpoint — the brain of the game
#  URL: GET /api/player
#  What it does: JavaScript calls this URL (not the browser).
#  Flask picks a random player and returns its data as JSON.
#  This is how Python talks to the frontend — via JSON over HTTP.
#
#  HOW THE FRONTEND ↔ BACKEND COMMUNICATION WORKS:
#    1. Page loads → JS calls fetch("/api/player")
#    2. Flask picks a random player dict from PLAYERS
#    3. jsonify() converts the Python dict → a JSON string
#    4. JS receives that JSON, parses it, and updates the DOM
# ─────────────────────────────────────────────────────────
@app.route("/api/player")
def get_player():
    player = random.choice(PLAYERS)

    # We shuffle the options so the correct answer isn't always in slot 0
    options = player["options"].copy()
    random.shuffle(options)

    return jsonify({
        "name": player["name"],
        "image": player["image"],   # just the filename, e.g. "messi.jpg"
        "options": options           # a shuffled list of 4 name strings
    })


# ─────────────────────────────────────────────────────────
#  Start the server
#  debug=True → auto-restarts when you save app.py (dev only!)
# ─────────────────────────────────────────────────────────
if __name__ == "__main__":
    app.run(debug=True)
