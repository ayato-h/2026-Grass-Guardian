import smtplib
import ssl
from email.message import EmailMessage

from config import GMAIL_ADDRESS, GMAIL_APP_PASSWORD, TO_EMAIL


def send_reminder(user, date, slot):
    message = EmailMessage()
    message["From"] = GMAIL_ADDRESS
    message["To"] = TO_EMAIL
    message["Subject"] = f"🌱 GitHubの草を生やそう！ ({slot}:00)"
    message.set_content(
        f"{user} さん\n\n"
        "今日はまだGitHubのContributionが確認できていません！\n\n"
        "忘れないうちにコミットしてPushしよう！\n\n"
        f"GitHub: https://github.com/{user}\n\n"
        f"確認日: {date} {slot}:00（日本時間）\n\n"
        "※Contributionの反映には時間がかかる場合があります。\n"
        "※GitHubにContributionとして表示される条件も確認してください。\n"
    )

    context = ssl.create_default_context()
    with smtplib.SMTP("smtp.gmail.com", 587, timeout=30) as server:
        server.ehlo()
        server.starttls(context=context)
        server.ehlo()
        server.login(GMAIL_ADDRESS, GMAIL_APP_PASSWORD.replace(" ", ""))
        server.send_message(message)

    print("Reminder email sent.")