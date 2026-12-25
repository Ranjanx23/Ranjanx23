"""Collect one public snapshot. A failed request aborts the entire build."""

import datetime as dt
import json, os, re, time
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlsplit
from collections import Counter

USER = "Ranjanx23"
ROOT = "https://api.github.com/"
TOKEN = os.getenv("GH_TOKEN")
CHOICE = ["touchgrass-ai", "CP_HUD", "AI-model", "Bank-Acc-System-java"]
QUERY = """query($login:String!, $start:DateTime!, $end:DateTime!) {
 user(login:$login) {
  pinnedItems(first:6, types:[REPOSITORY]) { nodes {
   ... on Repository { nameWithOwner isPrivate }
  } }
  contributionsCollection(from:$start,to:$end) {
   contributionCalendar { weeks { contributionDays { date contributionCount } } }
  }
 }
}"""


def request(path, body=None):
    api = not path.startswith("https://")
    headers = {"User-Agent": "yug-profile"}
    if api and TOKEN:
        headers["Authorization"] = "Bearer " + TOKEN
    if body:
        headers["Content-Type"] = "application/json"
    req = Request(
        ROOT + path if api else path,
        json.dumps(body).encode() if body else None,
        headers,
    )
    for n in range(3):
        delay = 3 ** (n + 1)
        try:
            with urlopen(req, timeout=25) as r:
                data = r.read()
                return json.loads(data) if api else data
        except HTTPError as e:
            if e.code not in (429, 403, 500, 502, 503, 504):
                raise
            if e.headers.get("X-RateLimit-Remaining") == "0":
                raise RuntimeError("Quota exhausted. Keeping last build.") from None
            delay = int(e.headers.get("Retry-After", delay))
            if delay > 45:
                raise
        except (URLError, TimeoutError):
            pass
        if n < 2:
            time.sleep(delay)
    raise RuntimeError("GitHub unavailable. Keeping last build.")


def calendar():
    now = dt.datetime.now(dt.timezone.utc)
    start = now.date() - dt.timedelta(days=364)
    if TOKEN:
        data = request(
            "graphql",
            dict(
                query=QUERY,
                variables=dict(
                    login=USER,
                    start=str(start) + "T00:00:00Z",
                    end=now.strftime("%Y-%m-%dT%H:%M:%SZ"),
                ),
            ),
        )
        if data.get("errors"):
            raise RuntimeError("GraphQL query failed")
        user = data["data"]["user"]
        pins = [
            x["nameWithOwner"].split("/")[1]
            for x in user["pinnedItems"]["nodes"]
            if x and not x["isPrivate"] and x["nameWithOwner"].startswith(USER + "/")
        ]
        days = {
            d["date"]: d["contributionCount"]
            for w in user["contributionsCollection"]["contributionCalendar"]["weeks"]
            for d in w["contributionDays"]
        }
    else:
        # Public preview without credentials. Only use complete, labelled cells.
        page = request(f"https://github.com/users/{USER}/contributions").decode()
        counts = dict(
            re.findall(
                r'for="(contribution-day-component-[\d-]+)"[^>]*>(No|\d+) contributions? on',
                page,
            )
        )
        days = {
            date: int(counts[key].replace("No", "0"))
            for date, key in re.findall(
                r'data-date="([\d-]+)" id="(contribution-day-component-[\d-]+)"', page
            )
        }
        pins = []
    dates = [start + dt.timedelta(days=i) for i in range(365)]
    return pins, [(date, days[str(date)]) for date in dates]


def search(kind, qualifier="", size=1):
    params = urlencode(
        dict(
            q=f"author:{USER} is:public {qualifier}".strip(),
            per_page=size,
            sort="committer-date" if kind == "commits" else "updated",
        )
    )
    result = request("search/" + kind + "?" + params)
    if result["incomplete_results"]:
        raise RuntimeError("Incomplete search")
    return result


def fetch():
    profile = request("users/" + USER)
    if (
        profile["id"] != 318322416
        or urlsplit(profile["avatar_url"]).hostname != "avatars.githubusercontent.com"
    ):
        raise ValueError("Unexpected profile")
    avatar = request(profile["avatar_url"])
    pins, days = calendar()
    repos = {}
    languages = Counter()
    page = 1
    while True:
        batch = request(f"users/{USER}/repos?per_page=100&page={page}&type=owner")
        for r in batch:
            if r["private"]:
                continue
            repos[r["name"]] = r
            if not r["fork"] and r["name"].lower() != USER.lower():
                r["bytes"] = request(f"repos/{USER}/{r['name']}/languages")
                languages.update(r["bytes"])
        if len(batch) < 100:
            break
        page += 1
    if len(repos) != profile["public_repos"]:
        raise RuntimeError("Incomplete repository list")
    selected = [
        repos[k]
        for k in dict.fromkeys(pins + CHOICE + sorted(repos))
        if k in repos and k.lower() != USER.lower()
    ][:4]
    commits = search("commits")
    prs = search("issues", "is:pr", 3)
    merged = search("issues", "is:pr is:merged", 2)
    issues = search("issues", "is:issue", 2)
    activity = list(
        {i["html_url"]: i for a in (prs, merged, issues) for i in a["items"]}.values()
    )
    activity.sort(key=lambda i: i["updated_at"], reverse=True)
    stats = [
        commits["total_count"],
        prs["total_count"],
        merged["total_count"],
        issues["total_count"],
        sum(r["stargazers_count"] for r in repos.values()),
        len(repos),
    ]
    return avatar, days, selected, languages, activity, stats


if __name__ == "__main__":
    from pathlib import Path
    from generate_assets import build

    build(Path(__file__).resolve().parents[1], *fetch())
