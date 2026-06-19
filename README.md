# Angel One Super Scalper (Python Version)

This is a Python-based replacement for the Google Apps Script Scalper. It runs locally or on a server, avoiding Google IP blocking issues, and connects to your Google Sheet to update market data in real-time.

## Prerequisites

1.  **Python 3.8+** installed.
2.  **Google Cloud Service Account** JSON file.

## Setup

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Google Sheets Setup
To allow this script to edit your Google Sheet, you must use a Service Account.

1.  Go to the [Google Cloud Console](https://console.cloud.google.com/).
2.  Create a new project (or use an existing one).
3.  Enable the **Google Sheets API** and **Google Drive API**.
4.  Create a **Service Account** under "IAM & Admin" > "Service Accounts".
5.  Create a JSON Key for this service account and download it.
6.  Rename the downloaded file to `service_account.json` and place it in the root directory.
7.  **Important:** Open your Google Sheet (`https://docs.google.com/spreadsheets/d/1HdyKAkZmpifK5spjQ85qLpy-pfCEMas-RefAzsKuaTA/edit?usp=sharing`) and **Share** it with the `client_email` address found inside your `service_account.json` file (give "Editor" access).

### 3. Configuration
1.  Copy `.env.example` to `.env`.
    ```bash
    cp .env.example .env
    ```
2.  Edit `.env` and verify your credentials.
    - `ANGEL_API_KEY`
    - `ANGEL_CLIENT_ID`
    - `ANGEL_PASSWORD`
    - `ANGEL_TOTP_SEED`

## Running the Scalper

Run the script from the root directory:

```bash
python -m angel_scalper.main
```

## Troubleshooting

- **Login Failed:** Check your credentials in `.env`.
- **Google Sheets Error:** Ensure `service_account.json` is present and the email inside it has Editor access to the sheet.
