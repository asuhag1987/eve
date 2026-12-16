import concurrent.futures
import io
import json
import tempfile
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.parse import urlsplit, parse_qs
import x_pilot as x


class Pilot(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        state = patch.object(x, "STATE", Path(tmp.name)/"state")
        state.start()
        self.addCleanup(state.stop)
        x.initialize()
        (x.STATE/"account").write_text("123")
        (x.STATE/"bearer").write_text("test-only")
        self.requests = []
        def send(req, timeout):
            self.requests.append(req)
            return io.BytesIO(json.dumps({"data":[{"id":"78","text":"untrusted"}]}).encode())
        op = patch.object(x.urllib.request, "build_opener")
        self.opener = op.start().return_value
        self.opener.open.side_effect = send
        self.addCleanup(op.stop)

    def test_public_read_surface(self):
        result = x.search_recent("a&expansions=author_id")
        self.assertEqual(result[0]["link"], "https://x.com/i/web/status/78")
        x.mentions("77")
        x.public_profile("@Eve")
        urls = [urlsplit(r.full_url) for r in self.requests]
        self.assertTrue(all(r.method == "GET" for r in self.requests))
        self.assertTrue(all(u.scheme == "https" and u.netloc == "api.x.com" for u in urls))
        self.assertEqual([u.path for u in urls], ["/2/tweets/search/recent","/2/users/123/mentions","/2/users/by/username/Eve"])
        self.assertNotIn("expansions", parse_qs(urls[0].query))
        for u in urls[:2]:
            self.assertEqual(parse_qs(u.query)["max_results"], ["10"])
        self.assertEqual(x.budget()["total_cents_left"], 1985)
        self.assertIsNone(x.NoRedirect().redirect_request(None,None,302,None,None,"https://example.org"))

    def test_mention_resolution(self):
        (x.STATE/"account").write_text("@Eve")
        self.opener.open.side_effect = [io.BytesIO(b'{"data":{"id":"42"}}'),
                                       io.BytesIO(b'{"data":[]}'),io.BytesIO(b'{"data":[]}')]
        self.assertEqual(x.mentions(), [])
        self.assertEqual(x.mentions(), [])
        self.assertEqual((x.STATE/"account").read_text(), "42")
        self.assertEqual(x.budget()["total_cents_left"], 1985)

    def test_pause_and_validation(self):
        for method, arg in [(x.public_profile,"a/../b"),(x.mentions,"1?max_results=100"),(x.search_recent," ")]:
            with self.assertRaises(ValueError):
                method(arg)
        (x.STATE/"PAUSED").touch()
        with self.assertRaises(ValueError):
            x.search_recent("blocked")
        self.assertFalse(self.requests)
        self.assertEqual(x.budget()["total_cents_left"], 2000)

    def test_failure_and_missing_state(self):
        self.opener.open.side_effect = TimeoutError("test-only")
        with self.assertRaisesRegex(ValueError, "Reservation retained"):
            x.search_recent("test")
        self.assertEqual(x.budget()["today_cents_left"], 195)
        with self.assertRaises(FileExistsError):
            x.initialize()
        (x.STATE/"pilot.db").rename(x.STATE/"offline")
        with self.assertRaises(x.sqlite3.OperationalError):
            x.reserve()

    def test_daily_reset_never_resets_experiment(self):
        with patch.object(x,"today",return_value="2026-12-31"):
            with x.connect() as db:
                db.execute("INSERT INTO reservations VALUES (?,?)",(x.today(),1995))
            with self.assertRaises(ValueError):
                x.reserve()
        with patch.object(x,"today",return_value="2027-01-01"):
            x.reserve()
            with self.assertRaises(ValueError):
                x.search_recent("past cap")
            self.assertEqual(x.budget()["total_cents_left"],0)
        self.assertFalse(self.requests)

    def test_racing_calls(self):
        def attempt(_):
            try:
                x.reserve()
                return 1
            except ValueError:
                return 0
        with concurrent.futures.ThreadPoolExecutor(6) as pool:
            self.assertEqual(sum(pool.map(attempt,range(50))),40)
        self.assertEqual(x.budget()["today_cents_left"],0)

    def test_restart_and_handoff(self):
        x.reserve()
        x.ask_owner(4, "Why now", "Consider introducing Eve", "123")
        home = x.STATE.parent
        x.STATE.rename(home/".eve-x-pilot")
        out = subprocess.check_output(
            [sys.executable, "-I", "-S", str(Path(x.__file__).resolve()), "inbox"],
            env={"HOME":str(home)}, text=True)
        self.assertIn("https://x.com/i/web/status/123", out)
        self.assertIn("Consider introducing Eve", out)
        self.assertIn("'total_cents_left': 1995", out)
        self.assertIn("'owner_minutes_left': 21", out)

    def test_owner_link_and_time(self):
        first=x.ask_owner(20,"Why now","A possible introduction","123")
        self.assertEqual(first["link"],"https://x.com/i/web/status/123")
        for args in [(6,"why","ask",""),(1,"why","ask","123"),(1,"why","bad\x1b",""),(2,"a","b","12?x"),(-5,"why","ask","")]:
            with self.assertRaises(ValueError):
                x.ask_owner(*args)
        x.ask_owner(5,"Decision","Consider an experiment")
        self.assertEqual(x.budget()["owner_minutes_left"],0)
        self.assertFalse(self.requests)


if __name__ == "__main__":
    unittest.main()
