import json
import os
from datetime import datetime, timedelta
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

from config import GITHUB_TOKEN, TIMEZONE, require_config
from mail_sender import send_reminder


GITHUB_GRAPHQL_URL = "https://api.github.com/graphql"


def request_json(request):
    try:
        with urlopen(request, timeout=30) as response:
            return json.load(response)
    except HTTPError as error:
        details = error.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {error.code}: {details}") from error
    except URLError as error:
        raise RuntimeError(f"GitHub request failed: {error}") from error


def get_today_contributions(target_date, timezone):
    tz = ZoneInfo(timezone)
    week_start = target_date - timedelta(days=target_date.weekday())
    start = datetime.combine(week_start, datetime.min.time(), tzinfo=tz)
    end = start + timedelta(days=7) - timedelta(microseconds=1)

    query = """
    query($from: DateTime!, $to: DateTime!) {
      viewer {
        login
        contributionsCollection(from: $from, to: $to) {
          contributionCalendar {
            weeks {
              contributionDays {
                date
                contributionCount
              }
            }
          }
        }
      }
    }
    """
    payload = json.dumps({
        "query": query,
        "variables": {"from": start.isoformat(), "to": end.isoformat()},
    }).encode()
    request = Request(
        GITHUB_GRAPHQL_URL,
        data=payload,
        headers={
            "Authorization": f"Bearer {GITHUB_TOKEN}",
            "Content-Type": "application/json",
            "User-Agent": "GitHub-Grass-Guardian",
        },
    )
    result = request_json(request)
    viewer = result.get("data", {}).get("viewer")
    if result.get("errors") or not viewer:
        raise RuntimeError(
            "GitHub GraphQL error: "
            + json.dumps(result.get("errors", result), ensure_ascii=False)
        )

    calendar = viewer["contributionsCollection"]["contributionCalendar"]
    days = [
        day
        for week in calendar["weeks"]
        for day in week["contributionDays"]
    ]
    target = target_date.isoformat()
    day = next((item for item in days if item["date"] == target), None)
    if day is None:
        raise RuntimeError(f"Contribution calendar has no entry for {target}.")

    return viewer["login"], day["contributionCount"]


def main():
    require_config()
    tz = ZoneInfo(TIMEZONE)
    now = datetime.now(tz)
    schedule = os.getenv("SCHEDULE", "")
    slot = (
        "17" if schedule == "0 8 * * *"
        else "22" if schedule == "0 13 * * *"
        else os.getenv("MANUAL_SLOT", "17")
    )

    user, count = get_today_contributions(now.date(), TIMEZONE)
    print(f"User: {user}; date: {now.date()}; contributions: {count}")
    if count > 0:
        print("Contribution found; no email sent.")
        return

    send_reminder(user, now.date(), slot)


if __name__ == "__main__":
    try:
        main()
    except (HTTPError, URLError, RuntimeError, ValueError) as error:
        raise SystemExit(f"ERROR: {error}") from error
