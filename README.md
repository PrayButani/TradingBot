# Binance Futures Testnet Trading Bot

A robust, CLI-based Python application for interacting with the Binance Futures Testnet (USDT-M), completely modularized with API separation, type handling, input validation, and `Rich` styling for an enhanced user experience.

## Delivery Scope

This module strictly fulfills the required objectives:

- Target Platform: Binance Futures Testnet (`https://testnet.binancefuture.com`)
- Support for Side constraints and Order Type constraints (MARKET & LIMIT).
- Rich application feedback utilizing unified CLI logging structures.

## Project Structure

- `bot/client.py`: Implements a pure `requests` wrapper around the Binance REST API, manually handling HMAC SHA256 signature logic for deep architectural demonstration.
- `bot/orders.py`: High-level wrapper for place order logic bridging logging and execution.
- `bot/validators.py`: Data integrity constraints and input validation logic.
- `bot/logging_config.py`: File-based configuration to persistently store order trails in `logs/`.
- `cli.py`: Interactive CLI employing `Typer` and `Rich` for user experience (an enhanced bonus iteration over simple argparsing).

## Setup Instructions

1. **Create a Python Virtual Environment** (requires Python 3.9+):
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```
2. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
3. **Environment Variables**:
   Copy the example environment file and attach your active Binance Futures Testnet API constraints.
   ```bash
   cp .env.example .env
   # Edit .env with your BINANCE_API_KEY and BINANCE_API_SECRET
   ```
BINANCE_API_KEY=IeHjylXAp2nomQLXL8pYVSP2MWOBfYT8jyjm1eRN2eUQdeR9Q79MsSYWivPHNayV
BINANCE_API_SECRET=WzXqZGxbtobyaA0yhU7WWjYyD08eoNcEEluc5t5HZhsKK4uJI2Kk2A7SLOvfE76j

## Usage Guidelines & Examples

The CLI offers dynamic fallbacks routing (interactively prompting for missing parameters) or standard explicit usage.

**View Help / Usage Guide:**

```bash
python cli.py --help
```

**Run a MARKET order:**

```bash
python cli.py place --symbol BTCUSDT --side BUY --type MARKET --qty 0.002
```

**Run a LIMIT order:**

```bash
python cli.py place --symbol ETHUSDT --side SELL --type LIMIT --qty 0.005 --price 65000
```

**Run a STOP_MARKET order:**

```bash
# Stop-market sell triggered at $90,000
python cli.py place --symbol BTCUSDT --side SELL --type STOP_MARKET --qty 0.01 --stop-price 90000
```

**View account balance:**

```bash
python cli.py account
```

## Logs

All bot activity and output logs are persisted neatly in `logs/trading_bot.log`.

Two sample logs (`market_order.log` and `limit_order.log`) are typically packaged alongside the code to serve as validation if testing constraints do not strictly map.
