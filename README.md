~# ⚽ Football Player Quiz — Setup Guide

## Project Structure

```
football_quiz/
│
├── app.py                  ← Flask backend (the server)
├── data/
│   └── players.json        ← Your player database
├── templates/
│   └── index.html          ← The only HTML page
└── static/
    ├── style.css           ← All styling
    ├── script.js           ← Game logic
    └── images/             ← ⚠️ YOU MUST CREATE THIS FOLDER
        ├── messi.jpg
        ├── ronaldo.jpg
        ├── mbappe.jpg
        ├── haaland.jpg
        └── neymar.jpg
```

---

## Step 1 — Install Dependencies

Open your terminal inside the `football_quiz/` folder and run:

```bash
pip install flask
```

---

## Step 2 — Add Player Images

1. Create the folder: `static/images/`
2. Add a `.jpg` image for each player, named **exactly** as listed in `players.json`:
   - `messi.jpg`
   - `ronaldo.jpg`
   - `mbappe.jpg`
   - `haaland.jpg`
   - `neymar.jpg`

> **Tip:** Download images from Google Images or Wikipedia. Make sure the filenames match exactly (lowercase, no spaces).

---

## Step 3 — Run the App

From inside `football_quiz/`, run:

```bash
python app.py
```

You'll see output like:
```
 * Running on http://127.0.0.1:5000
 * Debug mode: on
```

Open your browser and go to: **http://localhost:5000**

---

## How It Works (The Big Picture)

```
Browser                         Flask (Python)
  |                                  |
  |── GET / ─────────────────────►  index() renders index.html
  |◄── HTML + CSS + JS ────────────  sends page to browser
  |                                  |
  |── GET /api/player ──────────►   get_player() picks random player
  |◄── JSON { name, image, opts } ─  returns JSON
  |                                  |
  JS updates the DOM with the JSON data
```

**Key insight:** Flask and JavaScript communicate using **JSON over HTTP**.
Flask never touches the DOM. JavaScript never touches the file system.
They meet in the middle: JS asks, Flask answers in JSON.

---

## Adding More Players

Edit `data/players.json` — copy one player block and fill in:
- `"name"`: exact correct name
- `"image"`: filename (add the actual image to `static/images/`)
- `"options"`: array of exactly 4 names (1 correct + 3 wrong)

That's it — Flask loads the file on startup and will include the new player automatically.
