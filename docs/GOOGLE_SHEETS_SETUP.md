# Google Sheets job queue

## What is included

- `apps-script/Code.gs`: creates a Video Queue sheet and submits selected rows to GitHub using a repository-dispatch event.
- `.github/workflows/sheet-job-intake.yml`: receives and validates the request, then stores the JSON request as a short-lived Actions artifact.

## One-time setup

1. Open a new Google Sheet.
2. Select Extensions → Apps Script.
3. Replace the editor contents with the complete `apps-script/Code.gs` file from this repository and Save.
4. Reload the Google Sheet and use **SPS BAZAR Video Studio → ১. সেটআপ / Queue তৈরি**.
5. Create a GitHub fine-grained personal access token for only this repository. Grant **Contents: Read and write** permission, then use the menu item **২. GitHub Token সংরক্ষণ**. The token is saved in Apps Script Script Properties, not in sheet cells.
6. Add a story row, select that row, and choose **নির্বাচিত Row GitHub-এ পাঠান**.

Google will ask for Apps Script authorization on first use. This is a one-time Google permission step.

## Current limitation — important

This is the queue/intake integration only. It proves that a row can be sent from Sheets to GitHub and validated. It does **not** yet generate lyrics, singing/nasheed audio, images, animation, or the final MP4. The current Kaggle worker in this repository is still a GPU/FFmpeg smoke test. Do not treat a submitted row as a completed video.

The production generation worker must be added and benchmarked on the actual Kaggle T4 environment before the sheet status can truthfully be changed to In Progress/Completed automatically.

## Security

- Never paste the token into a cell, public repository file, issue, or chat.
- Do not upload the published reference MP4s to this public repository. They contain the channel's media assets; use private storage or Kaggle input when a later workflow needs them.
