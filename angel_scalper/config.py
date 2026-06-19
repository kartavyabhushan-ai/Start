import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Angel One Credentials
API_KEY = os.getenv("ANGEL_API_KEY")
CLIENT_ID = os.getenv("ANGEL_CLIENT_ID")
PASSWORD = os.getenv("ANGEL_PASSWORD")
TOTP_SEED = os.getenv("ANGEL_TOTP_SEED")

if not all([API_KEY, CLIENT_ID, PASSWORD, TOTP_SEED]):
    print("WARNING: Angel One credentials not found in environment variables.")

# Google Sheets Config
GOOGLE_SHEETS_CREDENTIALS_FILE = os.getenv("GOOGLE_SHEETS_CREDENTIALS_FILE", "service_account.json")
SPREADSHEET_URL = "https://docs.google.com/spreadsheets/d/1HdyKAkZmpifK5spjQ85qLpy-pfCEMas-RefAzsKuaTA/edit?usp=sharing"

# Trading Config
VOLUME_THRESHOLD = 500000
