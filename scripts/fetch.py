"""Fetch daily contribution totals without storing repository or event details."""

import json
import os
from datetime import date, timedelta
from pathlib import Path
from urllib.request import Request, urlopen

OUTPUT = Path(__file__).resolve().parents[1] / "data" / "github.json"
QUERY = """
{
  user(login: "gatsu000") {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""


def fetch():
    request = Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY}).encode(),
        headers={
            "Authorization": "Bearer " + os.environ["GITHUB_TOKEN"],
            "Content-Type": "application/json",
        },
    )
    with urlopen(request, timeout=30) as response:
        result = json.load(response)
    if result.get("errors"):
        raise RuntimeError("GitHub rejected the profile query")
    calendar = result["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    days = [day for week in calendar["weeks"] for day in week["contributionDays"]]
    counts = [day["contributionCount"] for day in days]
    if not 365 <= len(days) <= 367 or sum(counts) != calendar["totalContributions"]:
        raise ValueError("Incomplete contribution calendar")
    start = date.fromisoformat(days[0]["date"])
    for i, day in enumerate(days):
        if day["date"] != (start + timedelta(days=i)).isoformat():
            raise ValueError("Expected consecutive dates")
        if type(counts[i]) is not int or counts[i] < 0:
            raise ValueError("Expected nonnegative daily contribution count")
    return {
        "total": calendar["totalContributions"],
        "start": days[0]["date"],
        "counts": counts,
    }


if __name__ == "__main__":
    snapshot = fetch()
    OUTPUT.parent.mkdir(exist_ok=True)
    OUTPUT.write_text(json.dumps(snapshot, indent=2) + "\n")
