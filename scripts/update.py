
import os
import json
import urllib.request
import datetime
import math
import xml.etree.ElementTree as ET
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
            date
            weekday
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

    body = text(25, 30, "CONTRIBUTION MATRIX // LAST YEAR", 18, CYAN)
    previous_month = None
    for i, w in enumerate(weeks):
        days = w["contributionDays"]
        if days:
            month = datetime.date.fromisoformat(days[0]["date"]).strftime("%b")
            if month != previous_month:
                body += text(45 + i * 14, 65, month, 11)
                previous_month = month
        for d in days:
            n = d["contributionCount"]
            j = d["weekday"]
            x = 45 + i * 14 + j * 5
            base = 125 + j * 15
            h = min(48, n * 4)
            y = base - h
            c = CYAN if n else "#24343d"
            body += (
                f'<path d="M{x} {y}l8 -4 8 4 -8 4Z" fill="{c}"/>'
                f'<path d="M{x} {y}l8 4v{h}l-8 -4Z" fill="#1c6570"/>'
                f'<path d="M{x+8} {y+4}l8 -4v{h}l-8 4Z" fill="#12404c"/>'
            )
    body += text(25, 255, f"{cal['totalContributions']} visible contributions | {stamp}", 14)
    save("contributions.svg", 275, body)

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

def panel(x, y, w, h):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="#101923" stroke="#28515b"/>'

body = text(25, 32, "SYSTEM TELEMETRY // " + stamp, 17, CYAN)
body += panel(20, 52, 350, 245) + panel(385, 52, 495, 245)
body += text(40, 83, "GITHUB // VISIBLE DATA", 16, CYAN)
for i, (label, value) in enumerate(zip(["PUBLIC REPOS", "FOLLOWERS", "CONTRIBUTIONS"], gh)):
    y = 120 + i * 65
    body += text(40, y, label, 13) + text(40, y+29, value, 25, CYAN)
body += text(405, 83, "LEETCODE // PROBLEM SOLVING", 16, CYAN)
counts = [lc.get(k) for k in ["Easy", "Medium", "Hard"]]
colors = [CYAN, "#f4bb58", PINK]
body += '<circle cx="500" cy="185" r="67" fill="none" stroke="#26333f" stroke-width="13"/>'
if all(isinstance(n, int) and n >= 0 for n in counts) and sum(counts):
    circumference = 2 * math.pi * 67
    offset = 0
    for n, color in zip(counts, colors):
        length = circumference * n / sum(counts)
        if length:
            body += f'<circle cx="500" cy="185" r="67" fill="none" stroke="{color}" stroke-width="13" stroke-dasharray="{length} {circumference-length}" stroke-dashoffset="{-offset}" transform="rotate(-90 500 185)"/>'
        offset += length
body += f'<text x="500" y="185" text-anchor="middle" font-family="monospace" font-size="30" fill="{CYAN}">{escape(str(lc.get("All", "N/A")))}</text>'
body += '<text x="500" y="207" text-anchor="middle" font-family="monospace" font-size="12" fill="#bccbd7">SOLVED</text>'
for i, (label, value, color) in enumerate(zip(["EASY", "MEDIUM", "HARD"], counts, colors)):
    y = 125 + i * 60
    body += text(610, y, label, 14, color) + text(610, y+26, value if value is not None else "N/A", 24, color)
body += text(25, 323, "GitHub counts reflect token visibility; N/A = unavailable", 12)
save("telemetry.svg", 340, body)

# -----------------------------------------
# 5. Verify generated files
# -----------------------------------------

for filename in ["telemetry.svg", "contributions.svg"]:

    path = A / filename

    if not path.exists():
        raise FileNotFoundError(path)

    ET.parse(path)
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
