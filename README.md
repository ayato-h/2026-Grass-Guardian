# GitHub Grass Guardian

毎日14時・17時・22時（日本時間）にGitHubの当日Contributionを確認し、0件ならGmailで通知します。GitHub Actionsで動くため、PCを閉じていても実行されます。

## 必要なもの

- GitHub Personal Access Token（Contribution確認用。`read:user` 権限）
- Gmailアドレス
- Gmailアプリパスワード
- 通知先メールアドレス

Gmailアプリパスワードを使うにはGoogleアカウントで2段階認証を有効にしてください。Google CloudやOAuthクライアントの設定は不要です。

## GitHub Actionsの設定

リポジトリの **Settings → Secrets and variables → Actions → New repository secret** から、次のRepository Secretsを登録します。

| Secret名 | 値 |
| --- | --- |
| `GRASS_GITHUB_TOKEN` | GitHub Personal Access Token |
| `GMAIL_ADDRESS` | 送信元Gmailアドレス |
| `GMAIL_APP_PASSWORD` | Googleアカウントで発行したアプリパスワード（空白を除く） |
| `TO_EMAIL` | 通知先メールアドレス |

変更をデフォルトブランチへpushした後、Actionsタブから **GitHub Grass Guardian → Run workflow** で手動確認できます。  
Contributionが0件なら実際にメールを送信します。

## ローカルで実行する場合

`.env.example` を `.env` にコピーし、4つの認証値を入力してから実行します。

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python guardian.py
```

`.env` はGitに登録しないでください。GitHub Actionsでは`.env`の代わりにRepository Secretsを使います。

## スケジュール

GitHub ActionsのスケジュールはUTCです。各通知枠で日本時間の`05,15,25,35,45,55`分に再確認します（14時・17時・22時の各時間帯）。GitHubの混雑などで一度の起動が抜けても、その枠の後続チェックが補います。

各時間枠で最初に成功したチェックをActionsのキャッシュに記録し、同じ枠で何度もメールが送られないようにします。Contributionが0件なら最初の成功チェックでメールを送り、Contributionがある場合もその時間枠の確認を完了します。
