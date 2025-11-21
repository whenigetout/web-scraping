import sqlite3
import time
from pathlib import Path
from urllib.parse import urlparse

import requests
from concurrent.futures import ThreadPoolExecutor, as_completed

# ------------- CONFIG -------------
DB_PATH = Path("wpw.db")              # SQLite file
TABLE_NAME = "wallpapers"             # table with 'id' and 'url'
OUTPUT_DIR = Path("wallpapers/downloads")       # folder to save images

MAX_WORKERS = 16                      # parallel downloads (tune: 8–32)
TIMEOUT_SECONDS = 30                  # per-request timeout
RETRIES = 2                           # retries per URL
SLEEP_BETWEEN_BATCHES = 0.0           # optional pause between batches

USER_AGENT = "WallpaperDownloader/1.0 (+your_email@example.com)"
# ----------------------------------


def get_urls_from_db(db_path: Path, table: str):
    if not db_path.exists():
        raise FileNotFoundError(f"DB not found: {db_path}")

    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute(f"SELECT id, url FROM {table} WHERE url IS NOT NULL")
    rows = cur.fetchall()
    conn.close()

    return rows  # list of (id, url)


def sanitize_filename(name: str) -> str:
    # Basic sanitization for Windows / general filesystems
    invalid_chars = '<>:"/\\|?*'
    for ch in invalid_chars:
        name = name.replace(ch, "_")
    return name


def filename_from_url(row_id: int, url: str) -> Path:
    parsed = urlparse(url)
    basename = Path(parsed.path).name

    if not basename:
        basename = f"wallpaper_{row_id}"

    if "." not in basename:
        basename += ".jpg"

    basename = sanitize_filename(basename)
    return basename


def download_one(session: requests.Session, row_id: int, url: str, out_dir: Path) -> tuple[int, str, bool]:
    """
    Download a single image.
    Returns (row_id, url, success).
    """
    filename = filename_from_url(row_id, url)
    out_path = out_dir / filename

    if out_path.exists():
        print(f"[SKIP] {out_path.name} (already exists)")
        return row_id, url, True

    for attempt in range(1, RETRIES + 2):  # first try + RETRIES
        try:
            resp = session.get(url, stream=True, timeout=TIMEOUT_SECONDS)
            if resp.status_code != 200:
                print(f"[HTTP {resp.status_code}] {url}")
                return row_id, url, False

            with out_path.open("wb") as f:
                for chunk in resp.iter_content(chunk_size=8192):
                    if not chunk:
                        continue
                    f.write(chunk)

            print(f"[OK]   {out_path.name}")
            return row_id, url, True

        except requests.RequestException as e:
            print(f"[ERR]  {url} (attempt {attempt}/{RETRIES+1}): {e}")
            if attempt <= RETRIES:
                time.sleep(1.0)
            else:
                return row_id, url, False


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    rows = get_urls_from_db(DB_PATH, TABLE_NAME)
    print(f"Found {len(rows)} URLs in DB")

    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT})

    # Use a context manager for ThreadPoolExecutor
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        futures = []
        for row_id, url in rows:
            if not url:
                continue
            futures.append(
                executor.submit(download_one, session, row_id, url, OUTPUT_DIR)
            )

        # Iterate as tasks complete
        for i, future in enumerate(as_completed(futures), start=1):
            row_id, url, success = future.result()
            # optional: progress log
            print(f"Done {i}/{len(futures)} -> {url} ({'OK' if success else 'FAIL'})")

        if SLEEP_BETWEEN_BATCHES > 0:
            time.sleep(SLEEP_BETWEEN_BATCHES)


if __name__ == "__main__":
    main()
