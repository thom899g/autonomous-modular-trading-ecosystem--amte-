"""
AMTE Configuration Manager
Centralized configuration with environment variable fallbacks.
Firestore collections are defined here for consistent state management.
"""
import os
import logging
from dataclasses import dataclass
from typing import Optional
from datetime import timedelta

@dataclass
class ExchangeConfig:
    """Exchange API configuration"""
    name: str = "binance"
    api_key: str = ""
    api_secret: str = ""
    testnet: bool = True
    rate_limit: int = 1200  # requests per minute
    
@dataclass
class FirebaseConfig:
    """Firebase Firestore configuration"""
    project_id: str = "amte-production"
    credential_path: Optional[str] = None
    collections: dict = None
    
    def __post_init__(self):
        if self.collections is None:
            self.collections = {
                "market_data": "market_data",
                "portfolio_state": "portfolio_state",
                "strategy_params": "strategy_parameters",
                "execution_logs": "execution_logs",
                "risk_metrics": "risk_metrics"
            }

@dataclass
class DataConfig:
    """Data ingestion configuration"""
    symbols: list = None
    timeframes: list = None
    max_retries: int = 5
    retry_delay: int = 5  # seconds
    cache_ttl: int = 300  # seconds
    
    def __post_init__(self):
        if self.symbols is None:
            self.symbols = ["BTC/USDT", "ETH/USDT", "SOL/USDT"]
        if self.timeframes is None:
            self.timeframes = ["1m", "5m", "15m", "1h"]

@dataclass
class RiskConfig:
    """Risk management configuration"""
    max_position_size: float = 0.1  # 10% of portfolio per trade
    max_daily_loss: float = 0.02  # 2% max daily loss
    stop_loss_pct: float = 0.02  # 2% stop loss
    take_profit_pct: float = 0.04  # 4% take profit
    max_leverage: int = 3
    volatility_threshold: float = 0.05  # 5% daily volatility

@dataclass
class RLConfig:
    """Reinforcement Learning configuration"""
    learning_rate: float = 0.001
    discount_factor: float = 0.95
    exploration_rate: float = 0.1
    batch_size: int = 32
    memory_size: int = 10000
    training_interval: int = 100  # steps between training

class Config:
    """Main configuration singleton"""
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialize()
        return cls._instance
    
    def _initialize(self):
        # Load from environment variables with defaults
        self.exchange = ExchangeConfig(
            api_key=os.getenv("EXCHANGE_API_KEY", ""),
            api_secret=os.getenv("EXCHANGE_API_SECRET", ""),
            testnet=os.getenv("EXCHANGE_TESTNET", "True").lower() == "true"
        )
        
        self.firebase = FirebaseConfig(
            credential_path=os.getenv("FIREBASE_CREDENTIAL_PATH"),
            project_id=os.getenv("FIREBASE_PROJECT_ID", "amte-development")
        )
        
        self.data = DataConfig()
        self.risk = RiskConfig()
        self.rl = RLConfig()
        
        # Logging configuration
        self.log_level = os.getenv("LOG_LEVEL", "INFO").upper()
        self.log_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        
        # Performance monitoring
        self.metrics_interval = 60  # seconds
        self.health_check_interval = 30  # seconds
        
    def validate(self) -> bool:
        """Validate critical configuration"""
        errors = []
        
        if not self.exchange.api_key and not self.exchange.testnet:
            errors.append("API key required for production exchange")
            
        if self.risk.max_position_size > 0.5:
            errors.append("Max position size cannot exceed 50%")
            
        if self.risk.max_leverage > 10:
            errors.append("Leverage capped at 10x for safety")
            
        if errors:
            logging.error(f"Configuration errors: {errors}")
            return False
        return True