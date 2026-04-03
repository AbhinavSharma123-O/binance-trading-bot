import argparse
from rich.console import Console
from rich.panel import Panel
from bot.client import get_binance_client
from bot.validators import validate_inputs
from bot.orders import execute_order

console = Console()

def main():
    parser = argparse.ArgumentParser(description="Binance Futures Testnet Trading Bot")
    parser.add_argument("--symbol", type=str, required=True, help="Trading pair symbol (e.g., BTCUSDT)")
    parser.add_argument("--side", type=str, required=True, choices=['BUY', 'SELL', 'buy', 'sell'], help="Order side")
    parser.add_argument("--type", type=str, required=True, choices=['MARKET', 'LIMIT', 'STOP_MARKET', 'market', 'limit', 'stop_market'], help="Order type")
    parser.add_argument("--quantity", type=float, required=True, help="Order quantity")
    parser.add_argument("--price", type=float, help="Price (Required for LIMIT orders)")
    parser.add_argument("--stop_price", type=float, help="Stop Price (Required for STOP_MARKET orders)")

    args = parser.parse_args()

    console.print(Panel.fit("[bold cyan]Binance Futures Trading Bot[/bold cyan]", border_style="cyan"))

    try:
        # 1. Validate
        validate_inputs(args.symbol, args.side, args.type, args.quantity, args.price, args.stop_price)
        
        # 2. Setup Client
        client = get_binance_client()
        
        # 3. Print Request Summary
        console.print("[yellow]Order Request Summary:[/yellow]")
        console.print(f"  Symbol:   {args.symbol.upper()}")
        console.print(f"  Side:     {args.side.upper()}")
        console.print(f"  Type:     {args.type.upper()}")
        console.print(f"  Quantity: {args.quantity}")
        if args.price:
            console.print(f"  Price:    {args.price}")
            
        # 4. Execute
        console.print("\n[yellow]Executing...[/yellow]")
        response = execute_order(
            client=client,
            symbol=args.symbol,
            side=args.side,
            order_type=args.type,
            quantity=args.quantity,
            price=args.price,
            stop_price=args.stop_price
        )
        
        # 5. Print Response Details
        console.print("\n[bold green]Success! Order Placed.[/bold green]")
        console.print(f"  Order ID:     {response.get('orderId')}")
        console.print(f"  Status:       {response.get('status')}")
        console.print(f"  Executed Qty: {response.get('executedQty')}")
        
        avg_price = response.get('avgPrice')
        if avg_price and float(avg_price) > 0:
            console.print(f"  Avg Price:    {avg_price}")

    except ValueError as ve:
        console.print(f"\n[bold red]Validation Error:[/bold red] {str(ve)}")
    except Exception as e:
        console.print(f"\n[bold red]Execution Failed:[/bold red] Check bot.log for details. Error: {str(e)}")

if __name__ == "__main__":
    main()
