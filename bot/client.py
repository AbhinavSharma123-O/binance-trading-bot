import os
from binance.client import Client
from dotenv import load_dotenv
from .logging_config import logger

def get_binance_client() -> Client:
    load_dotenv()
    api_key = os.getenv('BINANCE_API_KEY')
    api_secret = os.getenv('BINANCE_API_SECRET')

    if not api_key or not api_secret:
        logger.error("API keys missing from environment variables.")
        raise EnvironmentError("Please set BINANCE_API_KEY and BINANCE_API_SECRET in your .env file.")

    logger.info("Initializing Binance Testnet Client.")
    
    client = Client(api_key, api_secret, testnet=True)
    
    # FORCE the library to use the Futures Testnet endpoint instead of Mainnet
    client.FUTURES_URL = 'https://testnet.binancefuture.com/fapi'
    
    return client
