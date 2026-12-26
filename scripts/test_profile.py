import datetime as dt
import unittest
from unittest.mock import patch
import fetch_data as f
import generate_assets as g


class ProfileTest(unittest.TestCase):
    def test_calendar(self):
        today = dt.datetime.now(dt.timezone.utc).date()
        rows = [
            dict(
                date=str(today - dt.timedelta(days=i)),
                contributionCount=int(i in (0, 1, 5, 6, 7)),
            )
            for i in range(365)
        ]
        payload = dict(
            data=dict(
                user=dict(
                    pinnedItems=dict(
                        nodes=[dict(nameWithOwner=f.USER + "/test", isPrivate=False)]
                    ),
                    contributionsCollection=dict(
                        contributionCalendar=dict(weeks=[dict(contributionDays=rows)])
                    ),
                )
            )
        )
        with patch.object(f, "TOKEN", "test"), patch.object(
            f, "request", return_value=payload
        ):
            pins, days = f.calendar()
            self.assertEqual(pins, ["test"])
            self.assertEqual(g.streak(days), [2, 3, 5])
            rows.pop()
            with self.assertRaises(KeyError):
                f.calendar()

    def test_fail_closed(self):
        with patch.object(f, "TOKEN", "test"), patch.object(
            f, "request", return_value={"errors": [{}]}
        ):
            with self.assertRaises(RuntimeError):
                f.calendar()

    def test_xml(self):
        card = g.card(
            dict(
                name="<test>",
                description="A & B",
                language="Python",
                stargazers_count=0,
                forks_count=0,
            )
        )
        self.assertIn("&lt;test&gt;", card)
        g.ElementTree.fromstring(card)

    def test_empty_day(self):
        self.assertEqual(g.streak([(None, 1), (None, 0)]), [0, 1, 1])


class RenderTest(unittest.TestCase):
    def test_preview(self):
        import tempfile

        with tempfile.TemporaryDirectory() as directory:
            root = g.Path(directory)
            avatar = g.BytesIO()
            g.Image.new("RGB", (36, 36), "red").save(avatar, "PNG")
            days = [
                (dt.date(2026, 1, 1) + dt.timedelta(days=i), i % 3) for i in range(365)
            ]

            def render():
                g.build(
                    root, avatar.getvalue(), days, [], f.Counter(Java=10), [], [0] * 6
                )
                return [file.read_bytes() for file in sorted(root.rglob("*.svg"))]

            first = render()
            self.assertEqual(len(first), 59)
            import re
            page = (root / "README.md").read_text()
            self.assertEqual(page.count("<img "), len(re.findall(r'<a href="https://[^"]+"[^>]*><img ', page)))
            for asset in re.findall(r'src="([^"]+)"', page):
                g.ElementTree.parse(root / asset)
            for skill in ("Python", "Prompting", "Agentic AI"):
                self.assertIn(f'alt="{skill}"', page)
            for key in ("tool-java", "lang-0"):
                mark = (root / "assets" / (key + ".svg")).read_text()
                self.assertIn("#0074BD", mark)
                self.assertIn("#EA2D2E", mark)
            self.assertEqual(first, render())


class RefreshTest(unittest.TestCase):
    def test_quota(self):
        error = f.HTTPError(
            "https://api.github.com", 403, "quota", {"X-RateLimit-Remaining": "0"}, None
        )
        with patch.object(f, "urlopen", side_effect=error) as call:
            with self.assertRaisesRegex(RuntimeError, "Quota"):
                f.request("users/" + f.USER)
            self.assertEqual(call.call_count, 1)

    def test_incomplete(self):
        with patch.object(f, "request", return_value={"incomplete_results": True}):
            with self.assertRaises(RuntimeError):
                f.search("issues")

    def test_public_only(self):
        from tempfile import TemporaryDirectory

        avatar = g.BytesIO()
        g.Image.new("RGB", (50, 50)).save(avatar, "PNG")
        data = {
            "users/"
            + f.USER: dict(
                id=318322416,
                avatar_url="https://avatars.githubusercontent.com/u/318322416",
                public_repos=1,
            ),
            "https://avatars.githubusercontent.com/u/318322416": avatar.getvalue(),
            "users/"
            + f.USER
            + "/repos?per_page=100&page=1&type=owner": [
                dict(name="private-example", private=True),
                dict(
                    name="public-example",
                    private=False,
                    language="Java",
                    description=None,
                    html_url=g.BASE + "/public-example",
                    homepage=None,
                    fork=False,
                    stargazers_count=2,
                    forks_count=0,
                ),
            ],
            "repos/" + f.USER + "/public-example/languages": {"Java": 12},
        }
        days = [(dt.date(2026, 1, 1) + dt.timedelta(days=i), 0) for i in range(365)]
        with TemporaryDirectory() as d, patch.object(
            f, "request", side_effect=data.__getitem__
        ), patch.object(f, "calendar", return_value=([], days)), patch.object(
            f, "search", return_value=dict(total_count=0, items=[])
        ):
            root = g.Path(d)
            g.build(root, *f.fetch())
            before = (root / "README.md").read_text()
            self.assertNotIn("private-example", before)
            self.assertNotIn("public-example", before)
            data["users/" + f.USER]["public_repos"] = 2
            with self.assertRaises(RuntimeError):
                g.build(root, *f.fetch())
            self.assertEqual(before, (root / "README.md").read_text())
