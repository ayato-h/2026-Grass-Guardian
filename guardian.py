import base64
import json
import os
import sys
from datetime import datetime, timedelta
from email.message import EmailMessage
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo


def request_json(request):
    try:
        with urlopen(request, timeout=30) as response:
            return json.load(response)
    except HTTPError as error:
        details = error.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {error.code}: {details}") from error
    except URLError as error:
        raise RuntimeError(f"Network request failed: {error}") from error


def require_env(*names):
    missing = [name for name in names if not os.environ.get(name)]
    if missing:
        sys.exit("Missing repository secrets: " + ", ".join(missing))


def get_github_contribution_count(token, start, end, target_date):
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
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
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
    days = [day for week in calendar["weeks"] for day in week["contributionDays"]]
    target = target_date.isoformat()
    day = next((day for day in days if day["date"] == target), None)
    if day is None:
        raise RuntimeError(f"GitHub did not return a contribution-calendar entry for {target}.")
    return viewer["login"], day["contributionCount"]


def get_google_access_token(client_id, client_secret, refresh_token):
    body = urlencode({
        "client_id": client_id,
        "client_secret": client_secret,
        "refresh_token": refresh_token,
        "grant_type": "refresh_token",
    }).encode()
    request = Request(
        "https://oauth2.googleapis.com/token",
        data=body,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    result = request_json(request)
    access_token = result.get("access_token")
    if not access_token:
        raise RuntimeError("Google OAuth response did not include an access token.")
    return access_token


def send_gmail(access_token, sender, recipient, subject, body):
    message = EmailMessage()
    message["From"] = sender
    message["To"] = recipient
    message["Subject"] = subject
    message.set_content(body)
    raw = base64.urlsafe_b64encode(message.as_bytes()).decode("ascii").rstrip("=")
    payload = json.dumps({"raw": raw}).encode()
    request = Request(
        "https://gmail.googleapis.com/gmail/v1/users/me/messages/send",
        data=payload,
        headers={
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
        },
    )
    result = request_json(request)
    if not result.get("id"):
        raise RuntimeError("Gmail API did not confirm the sent message.")


def main():
    require_env(
        "GITHUB_TOKEN",
        "GMAIL_ADDRESS",
        "TO_EMAIL",
        "GOOGLE_CLIENT_ID",
        "GOOGLE_CLIENT_SECRET",
        "GOOGLE_REFRESH_TOKEN",
    )
    jst = ZoneInfo("Asia/Tokyo")
    now = datetime.now(jst)
    week_start = now.date() - timedelta(days=now.weekday())
    start = datetime.combine(week_start, datetime.min.time(), tzinfo=jst)
    end = start + timedelta(days=7) - timedelta(microseconds=1)
    schedule = os.environ.get("SCHEDULE", "")
    slot = (
        "17" if schedule == "0 8 * * *"
        else "22" if schedule == "0 13 * * *"
        else os.environ.get("MANUAL_SLOT", "17")
    )

    user, count = get_github_contribution_count(
        os.environ["GITHUB_TOKEN"], start, end, now.date()
    )
    print(f"User: {user}; date: {now.date()}; contributions: {count}")
    if count > 0:
        print("Contribution found; no email sent.")
        return

    access_token = get_google_access_token(
        os.environ["GOOGLE_CLIENT_ID"],
        os.environ["GOOGLE_CLIENT_SECRET"],
        os.environ["GOOGLE_REFRESH_TOKEN"],
    )
    body = (
        f"{user} さん\n\n"
        "今日はまだGitHubのContributionが確認できていません！\n\n"
        "忘れないうちにコミットしてPushしよう！\n\n"
        f"GitHub: https://github.com/{user}\n\n"
        f"確認日時: {now.date()} {slot}:00（日本時間）\n\n"
        "※Contributionの反映には時間がかかる場合があります。\n"
        "※GitHubにContributionとして表示される条件も確認してください。\n"
    )
    send_gmail(
        access_token,
        os.environ["GMAIL_ADDRESS"],
        os.environ["TO_EMAIL"],
        f"🌱 GitHubの草を生やそう！ ({slot}:00)",
        body,
    )
    print("Reminder email sent through Gmail API.")


if __name__ == "__main__":
    try:
        main()
    except (HTTPError, URLError, RuntimeError) as error:
        sys.exit(f"ERROR: {error}")
