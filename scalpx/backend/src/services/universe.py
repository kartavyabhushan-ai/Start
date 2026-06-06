from sqlalchemy.orm import Session
from src.db.models import UniverseConfig, Instrument
import logging

logger = logging.getLogger(__name__)

class UniverseService:
    def __init__(self, db: Session):
        self.db = db

    def get_config(self) -> UniverseConfig:
        config = self.db.query(UniverseConfig).first()
        if not config:
            config = UniverseConfig(mode="DYNAMIC_TOP100", active_symbols=[])
            self.db.add(config)
            self.db.commit()
            self.db.refresh(config)
        return config

    def set_mode(self, mode: str) -> UniverseConfig:
        valid_modes = ["STATIC_WATCHLIST", "NIFTY100", "NIFTY200", "FNO_STOCKS", "DYNAMIC_TOP100"]
        if mode not in valid_modes:
            raise ValueError(f"Invalid mode. Must be one of {valid_modes}")

        config = self.get_config()
        config.mode = mode
        self.db.commit()
        return config

    def generate_dynamic_universe(self):
        """
        Called nightly by a cron job to rebuild DYNAMIC_TOP100 based on EOD data.
        """
        logger.info("Generating DYNAMIC_TOP100 universe...")
        config = self.get_config()

        # In a real scenario, this queries the historical_eod table to find
        # the top 100 instruments by average volume and volatility.
        # Here we mock the selection.

        top_symbols = ["RELIANCE", "HDFCBANK", "INFY", "ICICIBANK", "TCS", "ITC"]

        config.active_symbols = top_symbols
        self.db.commit()
        logger.info(f"Universe updated with {len(top_symbols)} symbols")
        return config
