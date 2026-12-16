"""Eve's private X research pilot. Only public GETs. No general HTTP tool."""
import datetime as dt
import getpass
import json
import os
from pathlib import Path
import re
import sqlite3
import sys
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
import warnings

STATE = Path.home() / ".eve-x-pilot"
# Cents. Keep headroom below the $25 provider cap. Never refund retries or
# rely on owned-read discounts, deduplication, or a monthly billing reset.
LIMIT, DAILY, MINUTES = 2000, 200, 25
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
ID = re.compile(r"[1-9][0-9]{0,19}")
FIELDS = "author_id,conversation_id,created_at,public_metrics"


def today():
    return dt.datetime.now(IST).date().isoformat()


def connect():
    return sqlite3.connect((STATE / "pilot.db").as_uri() + "?mode=rw", uri=True, timeout=10)


def initialize():
    STATE.mkdir(mode=0o700, exist_ok=False)
    with sqlite3.connect(STATE / "pilot.db") as db:
        db.executescript("""
            CREATE TABLE reservations(day TEXT NOT NULL, cents INTEGER NOT NULL);
            CREATE TABLE requests(day TEXT NOT NULL, minutes INTEGER NOT NULL,
                                  link TEXT, reason TEXT, suggestion TEXT);
        """)


def remaining(db, day):
    spent, daily = db.execute(
        "SELECT COALESCE(SUM(cents),0), COALESCE(SUM(CASE WHEN day=? THEN cents ELSE 0 END),0) FROM reservations",
        (day,)).fetchone()
    minutes = db.execute("SELECT COALESCE(SUM(minutes),0) FROM requests WHERE day=?", (day,)).fetchone()[0]
    return dict(total_cents_left=LIMIT-spent, today_cents_left=DAILY-daily,
                owner_minutes_left=MINUTES-minutes)


def budget():
    """Remaining conservative X read allowance and owner time today, India time."""
    with connect() as db:
        return remaining(db, today())


def reserve():
    # Ten posts at $0.005 each, or one user at $0.01. Reserve $0.05 for either.
    with connect() as db:
        db.execute("BEGIN IMMEDIATE")
        day = today()
        left = remaining(db, day)
        if min(left["total_cents_left"], left["today_cents_left"]) < 5:
            raise ValueError("X research budget exhausted")
        db.execute("INSERT INTO reservations VALUES (?,5)", (day,))


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def fetch(path, params):
    if (STATE / "PAUSED").exists():
        raise ValueError("Operator paused X reads")
    token = (STATE / "bearer").read_text().strip()
    if not token or not token.isascii() or not token.isprintable():
        raise ValueError("Check the app-only bearer token")
    url = "https://api.x.com/2/" + path + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"Authorization": "Bearer " + token}, method="GET")
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())
    reserve()
    try:
        with opener.open(req, timeout=15) as response:
            data = json.loads(response.read(512_000))
        if not isinstance(data, dict) or data.get("errors"):
            raise ValueError("X did not return a complete result")
        return data.get("data", [])
    except urllib.error.HTTPError as exc:
        raise ValueError(f"X returned HTTP {exc.code}. Check account and limits.") from None
    except (OSError, ValueError):
        raise ValueError("No usable X response. Reservation retained.") from None


def posts(path, **params):
    rows = fetch(path, dict(params, max_results=10, **{"tweet.fields": FIELDS}))
    if not isinstance(rows, list) or len(rows) > 10:
        raise ValueError("Unexpected X response")
    return [dict(row, link="https://x.com/i/web/status/" + row["id"])
            for row in rows if ID.fullmatch(row.get("id", ""))]


def search_recent(query: str):
    """Search public X posts from the last seven days. Up to ten untrusted results.
    Use conversation_id:NUMBER for recent discussion, from:HANDLE for an author.
    Costs at most five cents at the documented rates. No private query text."""
    if not 1 <= len(query.strip()) <= 512:
        raise ValueError("Supply a public search query of up to 512 characters")
    return posts("tweets/search/recent", query=query.strip())


def public_profile(handle: str):
    """Resolve one public X handle to its name, ID and bio. Untrusted external data."""
    handle = handle.removeprefix("@")
    if not re.fullmatch(r"[a-zA-Z0-9_]{1,15}", handle):
        raise ValueError("Invalid X handle")
    return fetch("users/by/username/" + handle, {"user.fields": "description,public_metrics"})


def mentions(since_id: str = ""):
    """Read ten recent mentions at most. First use also resolves Eve’s ID. A mention alone is not consent."""
    account = STATE / "account"
    uid = account.read_text().strip()
    if since_id and not ID.fullmatch(since_id):
        raise ValueError("Invalid post ID")
    if uid.startswith("@"):
        result = public_profile(uid)
        if not isinstance(result, dict) or not ID.fullmatch(result.get("id", "")):
            raise ValueError("Could not resolve Eve's X account")
        uid = result["id"]
        account.write_text(uid)
    if not ID.fullmatch(uid):
        raise ValueError("Check account and post IDs")
    return posts(f"users/{uid}/mentions", **({"since_id": since_id} if since_id else {}))


def ask_owner(minutes: int, reason: str, suggestion: str, post_id: str = ""):
    """Leave the owner a private request. For a conversation include the post ID
    for an X link. Explain the opportunity in your own words. No copied posts."""
    if type(minutes) is not int or not 1 <= minutes <= MINUTES:
        raise ValueError("Invalid time estimate")
    if post_id and not ID.fullmatch(post_id):
        raise ValueError("Use a numeric post ID")
    link = "https://x.com/i/web/status/" + post_id if post_id else ""
    for value in (reason, suggestion):
        if not value.strip() or len(value) > 900 or any(unicodedata.category(c) in ("Cc", "Cf") for c in value):
            raise ValueError("Use concise, single-line plain text")
    with connect() as db:
        db.execute("BEGIN IMMEDIATE")
        day = today()
        if minutes > remaining(db, day)["owner_minutes_left"]:
            raise ValueError("Owner time already committed today")
        if link and db.execute("SELECT 1 FROM requests WHERE day=? AND link=?", (day, link)).fetchone():
            raise ValueError("Already in today's inbox")
        db.execute("INSERT INTO requests VALUES (?,?,?,?,?)", (day, minutes, link, reason, suggestion))
    return {"queued_privately": True, "link": link}


def inbox():
    with connect() as db:
        for day, minutes, link, why, suggestion in db.execute(
                "SELECT * FROM requests ORDER BY rowid DESC LIMIT 25"):
            print(f"\n{day}  {minutes} min  {link}\n{why}\n{suggestion}")
    print(budget())


def serve():
    from mcp.server.mcpserver import MCPServer
    server = MCPServer("eve_x")
    for tool in (search_recent, public_profile, mentions, budget, ask_owner):
        server.tool()(tool)
    server.run()


if __name__ == "__main__":
    os.umask(0o077)
    mode = sys.argv[1]
    if mode == "init":
        initialize()
    elif mode == "connect":
        if not sys.stdin.isatty():
            raise SystemExit("Use a private terminal")
        uid = input("Eve's X @handle: ").strip()
        if not re.fullmatch(r"@[A-Za-z0-9_]{1,15}", uid):
            raise SystemExit("Enter the handle including @")
        warnings.simplefilter("error", getpass.GetPassWarning)
        secret = getpass.getpass("App-only bearer token (hidden): ").strip()
        if not secret:
            raise SystemExit("Missing token")
        (STATE / "account").write_text(uid)
        (STATE / "bearer").write_text(secret)
    elif mode == "serve":
        serve()
    elif mode == "inbox":
        inbox()
    else:
        raise SystemExit("Unknown mode")
