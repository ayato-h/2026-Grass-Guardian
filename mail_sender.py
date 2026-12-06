
import smtplib
import ssl
from email.message import EmailMessage
from html import escape

from config import GMAIL_ADDRESS, GMAIL_APP_PASSWORD, TO_EMAIL


def send_reminder(user, date, slot):
    safe_user = escape(user)
    safe_date = escape(str(date))
    safe_slot = escape(str(slot))

    message = EmailMessage()
    message["From"] = GMAIL_ADDRESS
    message["To"] = TO_EMAIL
    message["Subject"] = f"【DEV TRACKER】本日の活動状況について（{date}）"

    # テキスト版
    message.set_content(
        f"""
DEV TRACKER
開発活動管理システム / 自動通知

{user} さん

本日のGitHub Contributionが、
現時点で確認できておりません。

■ 本日の確認状況

ステータス：Contribution 未確認
確認日：{date}
確認時刻：{slot}:00（日本時間）
対象アカウント：{user}

GitHubプロフィール：
https://github.com/{user}

※ Contributionの反映には時間がかかる場合があります。
※ GitHubのContribution表示条件をご確認ください。

本メールは開発活動管理システムより
自動送信されています。

DEV TRACKER
AUTOMATED NOTIFICATION
"""
    )

    # HTML版
    html = f"""
    <!DOCTYPE html>
    <html lang="ja">
    <head>
      <meta charset="UTF-8">
    </head>
    <body style="
      margin: 0;
      padding: 40px 15px;
      background: #f4f5f7;
      font-family: -apple-system, BlinkMacSystemFont,
        'Helvetica Neue', 'Hiragino Kaku Gothic ProN',
        'Yu Gothic', Meiryo, sans-serif;
      color: #24292f;
    ">

      <div style="
        max-width: 560px;
        margin: auto;
        background: #ffffff;
        border: 1px solid #e5e7eb;
        border-radius: 12px;
        overflow: hidden;
      ">

        <!-- ヘッダー -->
        <div style="
          background: #171717;
          padding: 25px 32px;
          color: #ffffff;
        ">
          <div style="
            font-size: 16px;
            font-weight: bold;
            letter-spacing: 2px;
          ">
            ◈ DEV TRACKER
          </div>
          <div style="
            font-size: 11px;
            color: #a1a1aa;
            margin-top: 8px;
            letter-spacing: 1px;
          ">
            開発活動管理システム / 自動通知
          </div>
        </div>

        <!-- メイン -->
        <div style="padding: 36px 32px;">

          <div style="
            font-size: 11px;
            font-weight: bold;
            color: #d97706;
            letter-spacing: 1px;
            margin-bottom: 14px;
          ">
            ● 要確認
          </div>

          <h1 style="
            font-size: 25px;
            line-height: 1.5;
            color: #171717;
            margin: 0 0 28px;
          ">
            本日の活動状況について
          </h1>

          <p style="font-size: 15px; line-height: 1.9;">
            {safe_user} さん
          </p>

          <p style="
            font-size: 14px;
            line-height: 2;
            color: #52525b;
          ">
            本日のGitHub Contributionが、
            現時点で確認できておりません。
            <br>
            日々の継続的な開発活動をサポートするため、
            お知らせいたします。
          </p>

          <!-- ステータス -->
          <div style="
            background: #f8fafc;
            border: 1px solid #e5e7eb;
            border-radius: 8px;
            padding: 22px;
            margin: 28px 0;
          ">

            <div style="
              font-size: 12px;
              color: #71717a;
              font-weight: bold;
              margin-bottom: 18px;
            ">
              本日の確認状況
            </div>

            <div style="
              font-size: 15px;
              font-weight: bold;
              color: #d97706;
              margin-bottom: 20px;
            ">
              ● Contribution 未確認
            </div>

            <div style="
              font-size: 13px;
              line-height: 2.5;
              color: #52525b;
            ">
              <div>
                確認日
                <span style="float: right;">
                  {safe_date}
                </span>
              </div>
              <div>
                確認時刻
                <span style="float: right;">
                  {safe_slot}:00（日本時間）
                </span>
              </div>
              <div>
                対象アカウント
                <span style="float: right;">
                  {safe_user}
                </span>
              </div>
            </div>
          </div>

          <!-- ボタン -->
          <div style="
            text-align: center;
            margin: 32px 0;
          ">
            <a href="https://github.com/{safe_user}"
              style="
                display: inline-block;
                padding: 16px 30px;
                background: #171717;
                color: #ffffff;
                text-decoration: none;
                border-radius: 6px;
                font-size: 14px;
                font-weight: bold;
              ">
              GitHubプロフィールを確認する →
            </a>
          </div>

          <div style="
            padding: 18px;
            border-left: 3px solid #171717;
            background: #f8fafc;
            margin-top: 30px;
          ">
            <div style="
              font-size: 14px;
              font-weight: bold;
              color: #171717;
            ">
              継続は力なり。
            </div>
            <div style="
              font-size: 13px;
              color: #71717a;
              margin-top: 6px;
            ">
              今日の積み重ねを大切に。
            </div>
          </div>

          <p style="
            font-size: 11px;
            line-height: 1.9;
            color: #a1a1aa;
            margin-top: 28px;
          ">
            ※ Contributionの反映には時間がかかる場合があります。
            <br>
            ※ GitHubのContribution表示条件をご確認ください。
          </p>

        </div>

        <!-- フッター -->
        <div style="
          background: #f8fafc;
          border-top: 1px solid #e5e7eb;
          padding: 25px;
          text-align: center;
        ">
          <div style="
            font-size: 12px;
            font-weight: bold;
            letter-spacing: 2px;
            color: #52525b;
          ">
            DEV TRACKER
          </div>
          <div style="
            font-size: 11px;
            color: #a1a1aa;
            margin-top: 10px;
            line-height: 1.8;
          ">
            本メールは開発活動管理システムより
            自動送信されています。
          </div>
        </div>

      </div>
    </body>
    </html>
    """

    message.add_alternative(html, subtype="html")

    context = ssl.create_default_context()

    with smtplib.SMTP("smtp.gmail.com", 587, timeout=30) as server:
        server.ehlo()
        server.starttls(context=context)
        server.ehlo()
        server.login(
            GMAIL_ADDRESS,
            GMAIL_APP_PASSWORD.replace(" ", "")
        )
        server.send_message(message)

    print("Reminder email sent.")
