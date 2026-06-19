import unittest
from unittest.mock import MagicMock
from angel_scalper.main import process_data

class TestScalperLogic(unittest.TestCase):
    def test_process_data_logic(self):
        # Mock interfaces
        mock_angel = MagicMock()
        mock_sheets = MagicMock()

        # Mock Data
        mock_sheets.read_symbols.return_value = ["RELINFRA-EQ"]
        mock_angel.get_instrument_master.return_value = {"RELINFRA-EQ": "12345"}

        # Mock Market Data response (list of dicts)
        # Case 1: Scalp Buy (LTP > VWAP, Vol > 500000)
        mock_angel.get_market_data.return_value = [{
            "symbolToken": "12345",
            "lastPrice": 105.0,
            "ltp": 105.0,
            "prevClose": 100.0,
            "volume": 600000,
            "avgPrice": 102.0
        }]

        process_data(mock_angel, mock_sheets)

        # Verify update_results called with correct data
        # Row: [LTP, VWAP, VolStatus, Change%, "SYNCED", Trend, Action]
        # Change = (105-100)/100 = 5%
        # Trend = Bullish (105 > 102)
        # Action = SCALP BUY (Bullish + High Vol)

        expected_row = [105.0, 102.0, "🔥 HIGH", "5.00%", "SYNCED", "BULLISH", "🚀 SCALP BUY"]
        mock_sheets.update_results.assert_called_with([expected_row])

    def test_process_data_wait(self):
        # Mock interfaces
        mock_angel = MagicMock()
        mock_sheets = MagicMock()

        mock_sheets.read_symbols.return_value = ["RELINFRA-EQ"]
        mock_angel.get_instrument_master.return_value = {"RELINFRA-EQ": "12345"}

        # Case 2: Wait (LTP < VWAP)
        mock_angel.get_market_data.return_value = [{
            "symbolToken": "12345",
            "lastPrice": 98.0,
            "ltp": 98.0,
            "prevClose": 100.0,
            "volume": 600000,
            "avgPrice": 102.0
        }]

        process_data(mock_angel, mock_sheets)

        expected_row = [98.0, 102.0, "🔥 HIGH", "-2.00%", "SYNCED", "BEARISH", "WAIT"]
        mock_sheets.update_results.assert_called_with([expected_row])

if __name__ == '__main__':
    unittest.main()
