# Security notes

This is a public repository. Never commit:
- Kaggle API tokens or kaggle.json
- Telegram bot tokens
- Google service-account credentials
- private character reference photos or personal information
- licensed music/audio or unreleased video assets

Store automation credentials in GitHub Actions repository secrets. Use least-privilege credentials where available and rotate any token that is accidentally exposed.

Suggested secret names (add only when the relevant integration is ready):
- KAGGLE_API_TOKEN
- TELEGRAM_BOT_TOKEN
- TELEGRAM_CHAT_ID
- GOOGLE_SHEETS_CREDENTIALS (only if Sheets integration is enabled)

Do not put secret values in workflow logs. Public GitHub Releases are public downloads. Keep one release per video and do not delete a release until an independent backup has been verified.
