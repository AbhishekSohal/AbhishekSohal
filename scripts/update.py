
import os
import json
import urllib.request
import datetime
import re
from pathlib import Path
from xml.sax.saxutils import escape

print("Starting cyber profile update...", flush=True)

ROOT = Path(__file__).resolve().parents[1]
A = ROOT / "assets"
USER = "AbhishekSohal"
LEETCODE_USER = "Abhishek_Sohal"

A.mkdir(parents=True, exist_ok=True)

CYAN = "#38e9df"
PINK = "#ff347f"
BG = "#080b12"

stamp = datetime.datetime.now(
    datetime.timezone.utc
).strftime("%Y-%m-%d %H:%M UTC")

token = os.environ.get("GH_TOKEN")

if not token:
    raise RuntimeError("GH_TOKEN is missing")


def request(url, query=None, token=None):
    headers = {
        "User-Agent": "AS-profile",
        "Accept": "application/json"
    }

    if token:
        headers["Authorization"] = "Bearer " + token

    data = None

    if query:
        headers["Content-Type"] = "application/json"
        data = json.dumps({"query": query}).encode()

    req = urllib.request.Request(
        url,
        data=data,
        headers=headers
    )

    with urllib.request.urlopen(req, timeout=30) as response:
        result = json.load(response)

    if isinstance(result, dict) and result.get("errors"):
        raise RuntimeError(str(result["errors"]))

    return result


def text(x, y, s, size=17, color="#bccbd7"):
    return (
        f'<text x="{x}" y="{y}" '
        f'font-family="monospace" '
        f'font-size="{size}" fill="{color}">'
        f'{escape(str(s))}</text>'
    )


def save(name, h, body):
    path = A / name

    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'width="900" height="{h}" '
        f'viewBox="0 0 900 {h}">'
        f'<rect width="900" height="{h}" '
        f'rx="12" fill="{BG}"/>'
        f'{body}</svg>'
    )

    path.write_text(svg, encoding="utf-8")

    print(
        f"Generated {name}: {path.stat().st_size} bytes",
        flush=True
    )


# -----------------------------------------
# 1. GitHub statistics and contributions
# -----------------------------------------

print("Fetching GitHub statistics...", flush=True)

github_query = """
{
  user(login: "AbhishekSohal") {
    repositories(
      privacy: PUBLIC,
      ownerAffiliations: OWNER
    ) {
      totalCount
    }
    followers {
      totalCount
    }
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            contributionCount
          }
        }
      }
    }
  }
}
"""

gh = ["N/A"] * 3
failures = []

try:
    result = request(
        "https://api.github.com/graphql",
        github_query,
        token
    )

    u = result["data"]["user"]

    cal = u["contributionsCollection"][
        "contributionCalendar"
    ]

    weeks = cal["weeks"]

    gh = [
        u["repositories"]["totalCount"],
        u["followers"]["totalCount"],
        cal["totalContributions"]
    ]

    print("GitHub statistics:", gh, flush=True)

    body = text(
        25, 30,
        "CONTRIBUTION MATRIX // LAST YEAR",
        18, CYAN
    )

    for i, w in enumerate(weeks):
        for j, d in enumerate(w["contributionDays"]):

            n = d["contributionCount"]

            x = 65 + i * 14 + j * 5
            y = 105 + j * 12

            h = min(42, n * 4)
            y -= h

            c = CYAN if n else "#24343d"

            body += (
                f'<path d="M{x} {y}l10 -4 9 4 -10 4Z" '
                f'fill="{c}"/>'
                f'<path d="M{x} {y}l9 4v{h}l-9 -4Z" '
                f'fill="#1c6570"/>'
                f'<path d="M{x+9} {y+4}l10 -4v{h}l-10 4Z" '
                f'fill="#12404c"/>'
            )

    body += text(
        25, 205,
        f"{cal['totalContributions']} contributions | {stamp}",
        14
    )

    save("contributions.svg", 220, body)

except Exception as e:
    print(f"GitHub sync failed: {e!r}", flush=True)
    failures.append("GitHub")

    save(
        "contributions.svg",
        125,
        text(25, 35, "CONTRIBUTION MATRIX", 18, CYAN)
        + text(25, 75, "GitHub data unavailable", 17, PINK)
        + text(25, 105, stamp, 12)
    )


# -----------------------------------------
# 2. LeetCode statistics
# -----------------------------------------

print("Fetching LeetCode statistics...", flush=True)

leetcode_query = """
{
  matchedUser(username: "Abhishek_Sohal") {
    submitStatsGlobal {
      acSubmissionNum {
        difficulty
        count
      }
    }
  }
}
"""

lc = {}

try:
    result = request(
        "https://leetcode.com/graphql",
        leetcode_query
    )

    rows = result["data"]["matchedUser"][
        "submitStatsGlobal"
    ]["acSubmissionNum"]

    lc = {
        r["difficulty"]: r["count"]
        for r in rows
    }

    print("LeetCode statistics:", lc, flush=True)

except Exception as e:
    print(f"LeetCode sync failed: {e!r}", flush=True)
    failures.append("LeetCode")


# -----------------------------------------
# 3. Generate telemetry SVG
# -----------------------------------------

print("Generating telemetry dashboard...", flush=True)

labels = [
    "PUBLIC REPOS",
    "FOLLOWERS",
    "CONTRIBUTIONS",
    "LEETCODE SOLVED",
    "EASY",
    "MEDIUM",
    "HARD"
]

values = gh + [
    lc.get(k, "N/A")
    for k in ["All", "Easy", "Medium", "Hard"]
]

body = text(
    25, 32,
    "SYSTEM TELEMETRY // " + stamp,
    17, CYAN
)

for i, (label, value) in enumerate(zip(labels, values)):

    x = 25 + (i % 4) * 220
    y = 75 + (i // 4) * 85

    body += text(x, y, label, 13)
    body += text(x, y + 32, value, 27, CYAN)

body += text(
    25, 218,
    "N/A = source unavailable at last sync",
    12
)

save("telemetry.svg", 235, body)


# -----------------------------------------
# 4. Recent GitHub activity
# -----------------------------------------

print("Fetching recent GitHub activity...", flush=True)

try:
    events = request(
        f"https://api.github.com/users/{USER}/events/public",
        token=token
    )

    lines = []

    for e in events:

        name = e["repo"]["name"]
        typ = e["type"]
        date = e["created_at"][:10]

        lines.append(
            f"- `{date}` {typ} — "
            f"[{name}](https://github.com/{name})"
        )

        if len(lines) == 5:
            break

    f = ROOT / "README.md"
    s = f.read_text(encoding="utf-8")

    activity = "\n".join(lines) or "No recent public events."

    updated, count = re.subn(
        r"(?<=<!-- ACTIVITY:START -->).*?(?=<!-- ACTIVITY:END -->)",
        lambda match: "\n" + activity + "\n",
        s,
        flags=re.S
    )

    if count != 1:
        raise RuntimeError("Activity markers missing or duplicated")

    f.write_text(updated, encoding="utf-8")

    print(f"Found {len(lines)} public events.", flush=True)

except Exception as e:
    print(f"Activity sync failed: {e!r}", flush=True)
    failures.append("Activity")


# -----------------------------------------
# 5. Verify generated files
# -----------------------------------------

for filename in ["telemetry.svg", "contributions.svg"]:

    path = A / filename

    if not path.exists():
        raise FileNotFoundError(path)

    print(
        f"Verified {filename}: {path.stat().st_size} bytes",
        flush=True
    )

if failures:
    print(
        "::warning::Data synchronization failed for: "
        + ", ".join(failures),
        flush=True
    )
else:
    print("All data sources synchronized successfully.", flush=True)

print("Update execution completed.", flush=True)
