import os
from dotenv import load_dotenv
from binance.client import Client

# 1. Test Environment Variables
load_dotenv()
api_key = os.getenv('BINANCE_API_KEY')
api_secret = os.getenv('BINANCE_API_SECRET')

print("\n--- Key Check ---")
print(f"Key loaded: {api_key[:5]}...{api_key[-5:]}")
print(f"Key length: {len(api_key)} (Should be 64)")

# 2. Test Connection
print("\n--- Network Check ---")
try:
    client = Client(api_key, api_secret)
    client.FUTURES_URL = 'https://testnet.binancefuture.com/fapi'
    
    # Attempt to fetch account balance
    balances = client.futures_account_balance()
    usdt_balance = next((item for item in balances if item['asset'] == 'USDT'), None)
    
    print("SUCCESS: Connection established!")
    print(f"USDT Balance: {usdt_balance['balance']}")
except Exception as e:
    print(f"FAILED: {e}")
