# Google Sheets Nasheed Studio database

## Current implementation

The Apps Script file at apps-script/Code.gs now prepares four tabs:
- **Nasheed Library** — one canonical row per original nasheed, full lyrics, SHA-256 duplicate key, approval and production status.
- **Platform Metadata** — separate title, caption/description, hashtags and CTA for YouTube Shorts, Facebook Reels, Instagram Reels and TikTok.
- **Output Library** — per-platform output URL, Release URL, review/publishing status.
- **Settings** — repository, Bangladesh timezone, daily target and rollout status.

Only a row with Approval Status = **Approved** can be dispatched. Exact duplicate lyrics are blocked by SHA-256. This catches exact duplicates, not paraphrased/similar lyrics.

## One-time setup

1. Open the target Google Sheet.
2. Select Extensions → Apps Script.
3. Replace the editor contents with the complete current apps-script/Code.gs from this repository, then Save.
4. In Project Settings, set the Apps Script timezone to **Asia/Dhaka**. The setup function also sets the spreadsheet timezone.
5. Reload the Google Sheet.
6. Use **SPS BAZAR Nasheed Studio → ১. ডাটাবেজ সেটআপ / Update sheets**.
7. Create a GitHub fine-grained personal access token for only this repository, with Contents: Read and write permission, then use **২. GitHub Token সংরক্ষণ**. The token is stored in Script Properties, not in sheet cells.
8. Add original nasheed records in Nasheed Library. Fill Topic, Core Lesson, complete Lyrics, language, duration and mood. Keep Approval Status as Draft/Needs Review while editing.
9. Review the complete lyrics and change Approval Status to **Approved** only when ready.

## Daily two-nasheed schedule

The intended target is two approved nasheeds per Bangladesh day, at approximately 08:00 and 20:00 Asia/Dhaka, one job per trigger. The scheduler code includes a daily cap and an approved-only queue.

**Do not install/enable the time triggers yet.** The current GitHub sheet-job-intake workflow validates the event and stores a request artifact only; it does not yet launch the HeartMuLa audio worker or production video worker. The menu deliberately blocks scheduler installation until the production pipeline has passed end-to-end acceptance tests. This prevents two daily rows from being marked as generated when no media has actually been created.

## Current dispatch behaviour

Manual dispatch from a selected approved row sends a repository_dispatch event with the Nasheed ID, lyrics, lesson, duration, language, mood, approval state and target platforms. GitHub intake currently validates and archives that request. It is not a completed audio/video job. The sheet status is **Intake Accepted**. This only confirms GitHub received and archived the request; it does not mean media generation has been queued or completed. The GitHub Run ID cell remains blank until a future workflow callback can supply a real run ID.

## Security

- Never paste the token into a cell, public repository file, issue, or chat.
- Keep the Kaggle token in GitHub Secrets and Kaggle's private credentials dataset.
- Do not commit private media, generated masters, API keys or credentials to the public repository.
- Do not enable automatic social publishing during the initial rollout; human review is required.
