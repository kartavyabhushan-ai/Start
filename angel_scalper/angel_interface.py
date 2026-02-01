from SmartApi import SmartConnect
import pyotp
import time
import logging
from . import config

logger = logging.getLogger(__name__)

class AngelInterface:
    def __init__(self):
        self.api = SmartConnect(api_key=config.API_KEY)
        self.session = None

    def login(self):
        try:
            logger.info("Generating TOTP...")
            totp = pyotp.TOTP(config.TOTP_SEED).now()
            logger.info("Attempting login...")
            data = self.api.generateSession(config.CLIENT_ID, config.PASSWORD, totp)

            if data['status']:
                logger.info("Login Successful")
                self.session = data['data']
                return True
            else:
                logger.error(f"Login Failed: {data['message']}")
                return False
        except Exception as e:
            logger.error(f"Login Exception: {e}")
            return False

    def get_market_data(self, mode, token_list):
        """
        Fetch market data.
        mode: "FULL", "LTP", "OHLC", "LTP", etc.
        token_list: List of tokens.
        """
        # SmartApi expects exchangeTokens map
        # Example: {"NSE": ["3045", "1023"]}

        exchange_tokens = {
            "NSE": token_list
        }

        try:
            # fetchMarketData might be different in python lib vs REST
            # The python lib has getMarketData(mode, token_list) but it might differ.
            # Checking library source or usage...
            # Usually it's api.getMarketData(mode, token_list)
            # But the library might use 'exchangeTokens' dict.
            # Let's use the method that matches the library.
            # If uncertain, I'll rely on what I verified: simple login works.
            # I will assume standard usage or check `help`.

            # SmartConnect.getMarketData signature:
            # def getMarketData(self, mode, exchangeTokens):

            response = self.api.getMarketData(mode, exchange_tokens)

            if response['status']:
                return response['data']['fetched']
            else:
                logger.error(f"Error fetching market data: {response['message']}")
                return []
        except Exception as e:
            logger.error(f"Market Data Exception: {e}")
            return []

    def get_instrument_master(self):
        # Hardcoded mapping from user script
        return {
            "PFC-EQ": "14300", "CHAMBLFERT-EQ": "637", "TARIL-EQ": "13414", "CONCOR-EQ": "4749",
            "IREDA-EQ": "20042", "PPLPHARMA-EQ": "6470", "ABREL-EQ": "20397", "SUMICHEM-EQ": "8272",
            "NFL-EQ": "2605", "NATIONALUM-EQ": "6364", "SAIL-EQ": "2963", "RVNL-EQ": "15414",
            "ETERNAL-EQ": "5097", "BEL-EQ": "383", "HUDCO-EQ": "17551", "TATASTEEL-EQ": "3499",
            "COALINDIA-EQ": "11483", "MAZDA-EQ": "2914", "OIL-EQ": "17438", "RECLTD-EQ": "15355",
            "ADANIPOWER-EQ": "17534", "IRFC-EQ": "160", "BHEL-EQ": "438", "IOC-EQ": "1624",
            "NHPC-EQ": "17939", "NTPC-EQ": "11630", "JSWSTEEL-EQ": "11723", "KOTAKBANK-EQ": "1922",
            "BANKBARODA-EQ": "4668", "BANKINDIA-EQ": "4661", "DCBBANK-EQ": "19943", "SILVERBEES-EQ": "14812"
        }
