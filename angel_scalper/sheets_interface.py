import gspread
import logging
from . import config

logger = logging.getLogger(__name__)

class SheetsInterface:
    def __init__(self):
        try:
            self.gc = gspread.service_account(filename=config.GOOGLE_SHEETS_CREDENTIALS_FILE)
            self.sh = self.gc.open_by_url(config.SPREADSHEET_URL)
            self.sheet = self.sh.get_worksheet(0) # First tab
        except Exception as e:
            logger.error(f"Google Sheets Connection Error: {e}")
            logger.error("Make sure you have a valid 'service_account.json' file and have shared the sheet with the client email.")
            raise

    def read_symbols(self):
        try:
            # Assume symbols are in Column A, starting Row 3
            # Get all values from A3 down
            col_a = self.sheet.col_values(1)
            # col_a[0] is Row 1. col_a[2] is Row 3.
            if len(col_a) < 3:
                return []

            # Filter empty strings
            symbols = [s for s in col_a[2:] if s.strip()]
            return symbols
        except Exception as e:
            logger.error(f"Error reading symbols: {e}")
            return []

    def update_results(self, results):
        """
        results: List of lists (rows).
        Writes to Column B, starting Row 3.
        """
        if not results:
            return

        try:
            # Range: B3 : H(3 + len)
            start_row = 3
            end_row = start_row + len(results) - 1
            start_col = "B"
            end_col = "H" # 7 columns: B, C, D, E, F, G, H

            range_name = f"{start_col}{start_row}:{end_col}{end_row}"
            logger.info(f"Updating range {range_name} with {len(results)} rows.")

            # gspread v6+ uses keyword arguments or values first
            self.sheet.update(range_name=range_name, values=results)
            logger.info("Sheet updated successfully.")
        except Exception as e:
            logger.error(f"Error updating sheet: {e}")
