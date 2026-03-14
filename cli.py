import os
import sys
import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from dotenv import load_dotenv

from bot.client import BinanceFuturesClient
from bot.orders import place_order
from bot.validators import validate_symbol, validate_side, validate_order_type, validate_quantity, validate_price, validate_stop_price
from bot.logging_config import setup_logging

# Load availability of environment variables natively
load_dotenv()

app = typer.Typer(
    help="A simplistic Binance Futures Testnet Trading Bot.",
    add_completion=False
)
console = Console()

@app.command(name="place")
def place(
    symbol: str = typer.Option(..., "--symbol", "-s", prompt=True, help="Trading pair symbol (e.g., BTCUSDT)"),
    side: str = typer.Option(..., "--side", "-d", prompt=True, help="Order side (BUY or SELL)"),
    order_type: str = typer.Option(..., "--type", "-t", prompt=True, help="Order type (MARKET or LIMIT or STOP_MARKET)"),
    quantity: float = typer.Option(..., "--qty", "--quantity", "-q", prompt=True, help="Order quantity in base asset"),
    price: float = typer.Option(None, "--price", "-p", help="Order price (strictly required for LIMIT orders)"),
    stop_price: float = typer.Option(None, "--stop-price", help="Stop price for STOP_MARKET orders")
):
    """
    Executes an order on the Binance Futures Testnet (USDT-M) utilizing provided CLI values.
    """
    setup_logging()
    
    try:
        # Intelligently prompt for limit price if omitted 
        if order_type.upper() == "LIMIT" and price is None:
            price_input = typer.prompt("Price for LIMIT order")
            price = float(price_input)
            
        if order_type.upper() == "STOP_MARKET" and stop_price is None:
            stop_price_input = typer.prompt("Stop price for STOP_MARKET order")
            stop_price = float(stop_price_input)
            
        validated_symbol = validate_symbol(symbol)
        validated_side = validate_side(side)
        validated_order_type = validate_order_type(order_type)
        validated_qty = validate_quantity(quantity)
        validated_price = validate_price(price, validated_order_type)
        validated_stop_price = validate_stop_price(stop_price, validated_order_type)
        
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
            f"Price: [cyan]{validated_price if validated_price is not None else 'N/A'}[/cyan]\n"
            f"Stop Price: [cyan]{validated_stop_price if validated_stop_price is not None else 'N/A'}[/cyan]",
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
                price=validated_price,
                stop_price=validated_stop_price
            )

        # Tabular response summary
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

@app.command(name="account")
def account():
    """
    Retrieves the account balance on the Binance Futures Testnet.
    """
    setup_logging()
    
    try:
        api_key = os.getenv("BINANCE_API_KEY")
        api_secret = os.getenv("BINANCE_API_SECRET")
        
        if not api_key or not api_secret:
            console.print("[bold red]Startup Error:[/bold red] API credentials not found.")
            console.print("Please copy '.env.example' to '.env' and populate BINANCE_API_KEY and BINANCE_API_SECRET.")
            sys.exit(1)

        client = BinanceFuturesClient(api_key=api_key, api_secret=api_secret)

        with console.status("[bold green]Fetching account balances...[/bold green]", spinner="dots"):
            balances = client.get_account_balance()
            
        table = Table(title="Account Balances", show_header=True, header_style="bold magenta")
        table.add_column("Asset", style="cyan")
        table.add_column("Balance")
        table.add_column("Available")

        has_balance = False
        for asset in balances:
            balance = float(asset['balance'])
            if balance > 0:
                has_balance = True
                table.add_row(asset['asset'], str(asset['balance']), str(asset['availableBalance']))
                
        if has_balance:
            console.print(table)
        else:
            console.print("[yellow]No balances found or all balances are 0.[/yellow]")
            
    except Exception as base_err:
        console.print(f"[bold red]Execution Error:[/bold red] {base_err}")
        sys.exit(1)

if __name__ == "__main__":
    app()
