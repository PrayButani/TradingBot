import os
import sys
import time
import hmac
import hashlib
import logging
import requests
from pathlib import Path
from typing import Optional, Dict, Any
from urllib.parse import urlencode

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from dotenv import load_dotenv

# --- bot.logging_config ---
def setup_logging():
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    
    formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
    
    file_handler = logging.FileHandler(log_dir / "trading_bot.log")
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(formatter)
    
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)
    
    if root_logger.hasHandlers():
        root_logger.handlers.clear()
        
    root_logger.addHandler(file_handler)
    logging.getLogger("urllib3").setLevel(logging.WARNING)

# --- bot.validators ---
def validate_symbol(symbol: str) -> str:
    if not symbol.isalnum():
        raise ValueError("Symbol must be strictly alphanumeric (e.g., BTCUSDT).")
    return symbol.upper()

def validate_side(side: str) -> str:
    side = side.upper()
    if side not in ["BUY", "SELL"]:
        raise ValueError("Side must be exactly 'BUY' or 'SELL'.")
    return side

def validate_order_type(order_type: str) -> str:
    order_type = order_type.upper()
    if order_type not in ["MARKET", "LIMIT"]:
        raise ValueError("Order type must be 'MARKET' or 'LIMIT'.")
    return order_type

def validate_quantity(quantity: float) -> float:
    if quantity <= 0:
        raise ValueError("Quantity must be strictly greater than 0.")
    return float(quantity)

def validate_price(price: float, order_type: str) -> float:
    if order_type.upper() == "LIMIT":
        if price is None or price <= 0:
            raise ValueError("A valid price strictly greater than 0 is required for LIMIT orders.")
        return float(price)
    return None

# --- bot.client ---
class BinanceFuturesClient:
    BASE_URL = "https://testnet.binancefuture.com"

    def __init__(self, api_key: str, api_secret: str):
        self.api_key = api_key
        self.api_secret = api_secret
        self.session = requests.Session()
        self.session.headers.update({
            "X-MBX-APIKEY": self.api_key
        })

    def _sign(self, params: dict) -> str:
        query_string = urlencode(params)
        return hmac.new(
            self.api_secret.encode('utf-8'),
            query_string.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()

    def _request(self, method: str, endpoint: str, signed: bool = False, **kwargs):
        url = f"{self.BASE_URL}{endpoint}"
        params = kwargs.get('params', {})
        
        if signed:
            params['timestamp'] = int(time.time() * 1000)
            params = {k: v for k, v in params.items() if v is not None}
            params['signature'] = self._sign(params)
            kwargs['params'] = params
            
        response = self.session.request(method, url, **kwargs)
        if response.status_code >= 400:
            error_data = response.json()
            raise Exception(f"Binance API Error: {error_data.get('msg', response.text)} (Code: {error_data.get('code', 'N/A')})")
        return response.json()

    def post_order(self, symbol: str, side: str, order_type: str, quantity: float, price: float = None):
        params = {
            "symbol": symbol.upper(),
            "side": side.upper(),
            "type": order_type.upper(),
            "quantity": quantity
        }
        
        if order_type.upper() == "LIMIT":
            params["price"] = price
            params["timeInForce"] = "GTC"
            
        return self._request("POST", "/fapi/v1/order", signed=True, params=params)

# --- bot.orders ---
logger = logging.getLogger(__name__)

def place_order(client: BinanceFuturesClient, symbol: str, side: str, order_type: str, quantity: float, price: Optional[float] = None) -> Dict[str, Any]:
    logger.info(f"Initiating order request - Symbol: {symbol}, Side: {side}, Type: {order_type}, Qty: {quantity}, Price: {price if price else 'MARKET'}")
    
    try:
        response = client.post_order(symbol=symbol, side=side, order_type=order_type, quantity=quantity, price=price)
        
        logger.info(
            f"Order successful. OrderID: {response.get('orderId')}, "
            f"Status: {response.get('status')}, "
            f"Executed Qty: {response.get('executedQty')}, "
            f"Average Price: {response.get('avgPrice')}"
        )
        return response
    except Exception as e:
        logger.error(f"Order failed: {str(e)}")
        raise

# --- cli ---
load_dotenv()

app = typer.Typer(
    help="A simplistic Binance Futures Testnet Trading Bot.",
    add_completion=False
)
console = Console()

@app.command()
def trade(
    symbol: str = typer.Option(..., "--symbol", "-s", prompt=True, help="Trading pair symbol (e.g., BTCUSDT)"),
    side: str = typer.Option(..., "--side", "-d", prompt=True, help="Order side (BUY or SELL)"),
    order_type: str = typer.Option(..., "--type", "-t", prompt=True, help="Order type (MARKET or LIMIT)"),
    quantity: float = typer.Option(..., "--qty", "-q", prompt=True, help="Order quantity in base asset"),
    price: float = typer.Option(None, "--price", "-p", help="Order price (strictly required for LIMIT orders)")
):
    """
    Executes an order on the Binance Futures Testnet (USDT-M) utilizing provided CLI values.
    """
    setup_logging()
    
    try:
        if order_type.upper() == "LIMIT" and price is None:
            price_input = typer.prompt("Price for LIMIT order")
            price = float(price_input)
            
        validated_symbol = validate_symbol(symbol)
        validated_side = validate_side(side)
        validated_order_type = validate_order_type(order_type)
        validated_qty = validate_quantity(quantity)
        validated_price = validate_price(price, validated_order_type)
        
        api_key = os.getenv("BINANCE_API_KEY")
        api_secret = os.getenv("BINANCE_API_SECRET")
        
        if not api_key or not api_secret:
            console.print("[bold red]Startup Error:[/bold red] API credentials not found.")
            console.print("Please copy '.env.example' to '.env' and populate BINANCE_API_KEY and BINANCE_API_SECRET.")
            sys.exit(1)

        client = BinanceFuturesClient(api_key=api_key, api_secret=api_secret)

        console.print(Panel.fit(
            f"Symbol: [cyan]{validated_symbol}[/cyan]\n"
            f"Side: [cyan]{validated_side}[/cyan]\n"
            f"Type: [cyan]{validated_order_type}[/cyan]\n"
            f"Quantity: [cyan]{validated_qty}[/cyan]\n"
            f"Price: [cyan]{validated_price if validated_price else 'N/A'}[/cyan]",
            title="[bold blue]Order Request Preview[/bold blue]",
            border_style="blue"
        ))

        with console.status("[bold green]Sending request to Binance Futures Testnet...[/bold green]", spinner="dots"):
            response = place_order(
                client=client, 
                symbol=validated_symbol, 
                side=validated_side, 
                order_type=validated_order_type, 
                quantity=validated_qty, 
                price=validated_price
            )

        table = Table(title="Order Execution Summary", show_header=True, header_style="bold magenta")
        table.add_column("Key", style="dim", width=20)
        table.add_column("Value")

        table.add_row("Order ID", str(response.get('orderId', 'N/A')))
        table.add_row("Current Status", str(response.get('status', 'N/A')))
        table.add_row("Executed Qty", str(response.get('executedQty', '0')))
        table.add_row("Avg Fill Price", str(response.get('avgPrice', '0')))
        table.add_row("Client Order ID", str(response.get('clientOrderId', 'N/A')))

        console.print(table)
        console.print("\n[bold green]✅ Success: Order has been securely transmitted and recorded![/bold green]")
        
    except ValueError as val_err:
        console.print(f"[bold red]Validation Error:[/bold red] {val_err}")
        sys.exit(1)
    except Exception as base_err:
        console.print(f"[bold red]Execution Error:[/bold red] {base_err}")
        sys.exit(1)

if __name__ == "__main__":
    app()
