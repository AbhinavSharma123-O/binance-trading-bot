# Binance Futures Testnet Trading Bot

A clean, modular Python CLI application for placing orders on the Binance USDT-M Futures Testnet. Built as an application task for Primetrade.ai.

## Features
- **Order Types**: Supports `MARKET`, `LIMIT`, and a bonus `STOP_MARKET` order.
- **Validation**: Strict input validation prevents malformed API requests.
- **Error Handling**: Catches specific Binance API exceptions and network failures.
- **Logging**: Dedicated logging configuration capturing request attempts, successes, and failure reasons.
- **Clean UI**: Utilizes `rich` for formatted, readable console outputs.

## Setup Instructions

1. **Clone the repository and navigate to the directory:**
   ```bash
   git clone <your-repo-link>
   cd trading_bot
Set up a virtual environment (Recommended):

Bash
python -m venv venv
source venv/bin/activate  # On Windows use: venv\Scripts\activate
Install dependencies:

Bash
pip install -r requirements.txt
Configure Environment Variables:
Create a .env file in the root directory and add your Binance Testnet credentials:

Plaintext
BINANCE_API_KEY=your_testnet_api_key
BINANCE_API_SECRET=your_testnet_api_secret
How to Run Examples
1. Place a MARKET Order (Buy 0.01 BTC):

Bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
2. Place a LIMIT Order (Sell 0.01 BTC at $90,000):

Bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 90000
3. Place a STOP_MARKET Order (Buy 0.01 BTC if price hits $95,000):

Bash
python cli.py --symbol BTCUSDT --side BUY --type STOP_MARKET --quantity 0.01 --stop_price 95000
Assumptions
The user has sufficient USDT testnet balance to place these orders.

The user inputs quantities that meet Binance's minimum notional value requirements for the chosen ticker.