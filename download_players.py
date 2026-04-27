import json
import time
import urllib.request
import urllib.parse
import urllib.error
from pathlib import Path

# ── Config ────────────────────────────────────────────────────────────────────

PLAYERS_FILE = "data/players.json"
OUTPUT_DIR   = Path("static/images")

# Wikimedia's rate limit policy requires a descriptive User-Agent.
# Format: AppName/Version (contact info). This is why you got 403s —
# the default urllib agent ("Python-urllib/3.x") is blocked outright.
HEADERS = {
    "User-Agent": "FootballQuizApp/1.0 (your-email@example.com)"
}

# ── Step 1: Ask Wikimedia for the real image URL ──────────────────────────────

def get_wikimedia_url(filename: str) -> str | None:
    """
    Query the Wikimedia API to get the canonical direct-download URL
    for a file. This is the correct way — no URL string hacking.

    The API endpoint we're using:
        https://en.wikipedia.org/w/api.php
            ?action=query          ← we're querying metadata
            &titles=File:<name>    ← for this specific file
            &prop=imageinfo        ← we want image metadata
            &iiprop=url            ← specifically, the direct URL
            &format=json

    Wikimedia stores all media under canonical "File:" titles.
    The API returns the real, stable CDN URL (on upload.wikimedia.org).
    """
    # url-encode the filename so spaces become %20 etc.
    encoded = urllib.parse.quote(f"File:{filename}")

    api_url = (
        "https://en.wikipedia.org/w/api.php"
        f"?action=query"
        f"&titles={encoded}"
        f"&prop=imageinfo"
        f"&iiprop=url"
        f"&format=json"
    )

    req = urllib.request.Request(api_url, headers=HEADERS)

    try:
        with urllib.request.urlopen(req, timeout=10) as response:
            data = json.loads(response.read().decode())

        # The API response nests pages under an arbitrary numeric key.
        # We use next(iter(...)) to grab whichever key is there.
        pages = data["query"]["pages"]
        page  = next(iter(pages.values()))

        # "imageinfo" is a list; we want the first (only) entry
        return page["imageinfo"][0]["url"]

    except (KeyError, IndexError):
        print(f"  ✗ API returned no imageinfo for '{filename}'")
        return None
    except urllib.error.HTTPError as e:
        print(f"  ✗ HTTP {e.code} from API for '{filename}'")
        return None


# ── Step 2: Download the image from the real URL ──────────────────────────────

def download_image(direct_url: str, save_path: Path) -> bool:
    """
    Download from the canonical Wikimedia CDN URL.
    Returns True on success, False on failure.
    """
    req = urllib.request.Request(direct_url, headers=HEADERS)

    try:
        with urllib.request.urlopen(req, timeout=15) as response:
            save_path.write_bytes(response.read())
        return True

    except urllib.error.HTTPError as e:
        print(f"  ✗ HTTP {e.code} downloading image")
        return False
    except urllib.error.URLError as e:
        print(f"  ✗ Network error: {e.reason}")
        return False


# ── Step 3: Wire it together ──────────────────────────────────────────────────

def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    with open(PLAYERS_FILE, encoding="utf-8") as f:
        players = json.load(f)

    print(f"Found {len(players)} players. Starting download...\n")

    for player in players:
        local_filename = player["image"]          # e.g. "messi.jpg"
        save_path      = OUTPUT_DIR / local_filename
        
        # ── IMPORTANT: what Wikimedia calls the file ──────────────────────────
        # The filename in YOUR json ("messi.jpg") is just a local alias.
        # You need to put the REAL Wikimedia filename here.
        # Find it by going to the image's Wikipedia page and looking at the URL:
        #   https://en.wikipedia.org/wiki/File:Leo_Messi_v_Nigeria_2018.jpg
        # The part after "File:" is the real filename.
        wiki_filename = player.get("wiki_filename", local_filename)

        print(f"Processing: {player['name']}")

        if save_path.exists():
            print(f"  ✓ Already exists, skipping\n")
            continue

        # Step A: resolve the real URL via API
        print(f"  → Querying API for '{wiki_filename}'...")
        direct_url = get_wikimedia_url(wiki_filename)

        if not direct_url:
            print(f"  ✗ Skipping {player['name']}\n")
            continue

        print(f"  → Downloading from CDN...")

        # Step B: download it
        if download_image(direct_url, save_path):
            print(f"  ✓ Saved as '{local_filename}'\n")
        else:
            print(f"  ✗ Failed to save '{local_filename}'\n")

        # ── Rate limiting ─────────────────────────────────────────────────────
        # 2 seconds between players is fine. The 429 you got earlier was
        # because you were hammering both the API AND the CDN simultaneously
        # without pausing between players. One sleep per player loop is enough.
        time.sleep(2)

    print("Done.")


if __name__ == "__main__":
    main()