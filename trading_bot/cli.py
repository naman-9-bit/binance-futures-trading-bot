#!/usr/bin/env python3
"""
CLI entry point for Binance Futures Trading Bot.
Supports placing MARKET, LIMIT, STOP_MARKET, STOP_LIMIT, and OCO orders via command line.
"""

import argparse
import sys
import os
from pathlib import Path
from dotenv import load_dotenv

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from bot.client import BinanceFuturesClient, BinanceClientError
from bot.orders import OrderManager
from bot.validators import ValidationError
from bot.logging_config import setup_logger

# Load environment variables
load_dotenv()

logger = setup_logger("cli")


def print_banner():
    """Print application banner."""
    banner = """
╔═══════════════════════════════════════════════════════════╗
║                                                           ║
║      🚀 BINANCE FUTURES TRADING BOT (TESTNET)            ║
║                                                           ║
║      Professional CLI Trading Tool                       ║
║      Version 2.0.0 - Enhanced Edition                    ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝
"""
    print(banner)


def create_parser() -> argparse.ArgumentParser:
    """
    Create and configure argument parser.
    
    Returns:
        Configured ArgumentParser
    """
    parser = argparse.ArgumentParser(
        description='Binance Futures Testnet Trading Bot - Place orders via CLI',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  
  # Place a MARKET BUY order
  python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
  
  # Place a LIMIT SELL order
  python cli.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.01 --price 2000
  
  # Place a STOP_MARKET order
  python cli.py --symbol BTCUSDT --side SELL --type STOP_MARKET --quantity 0.001 --stop-price 30000
  
  # Place a STOP_LIMIT order
  python cli.py --symbol BTCUSDT --side SELL --type STOP_LIMIT --quantity 0.001 \\
    --stop-price 30000 --price 29900
  
  # Place an OCO order (One-Cancels-Other)
  python cli.py --symbol BTCUSDT --side BUY --quantity 0.001 --oco \\
    --price 40000 --stop-price 30000 --stop-limit-price 29900
  
  # Test API connectivity
  python cli.py --test
  
  # Check current price
  python cli.py --check-price BTCUSDT
  
  # View account information
  python cli.py --account-info
  
  # Enable debug logging
  python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001 --debug
        """
    )
    
    # Order parameters
    parser.add_argument(
        '--symbol', '-s',
        type=str,
        help='Trading symbol (e.g., BTCUSDT, ETHUSDT)'
    )
    
    parser.add_argument(
        '--side',
        type=str,
        choices=['BUY', 'SELL', 'buy', 'sell'],
        help='Order side: BUY or SELL'
    )
    
    parser.add_argument(
        '--type', '-t',
        type=str,
        choices=['MARKET', 'LIMIT', 'STOP_MARKET', 'STOP_LIMIT', 
                 'market', 'limit', 'stop_market', 'stop_limit'],
        help='Order type: MARKET, LIMIT, STOP_MARKET, or STOP_LIMIT'
    )
    
    parser.add_argument(
        '--quantity', '-q',
        type=str,
        help='Order quantity (e.g., 0.001 for BTC)'
    )
    
    parser.add_argument(
        '--price', '-p',
        type=str,
        default=None,
        help='Limit price (required for LIMIT and STOP_LIMIT orders)'
    )
    
    parser.add_argument(
        '--stop-price',
        type=str,
        default=None,
        help='Stop price (required for STOP_MARKET and STOP_LIMIT orders)'
    )
    
    parser.add_argument(
        '--stop-limit-price',
        type=str,
        default=None,
        help='Stop limit price (for STOP_LIMIT in OCO orders)'
    )
    
    # OCO order flag
    parser.add_argument(
        '--oco',
        action='store_true',
        help='Place OCO (One-Cancels-Other) order (requires --price, --stop-price, --stop-limit-price)'
    )
    
    # Utility commands
    parser.add_argument(
        '--test',
        action='store_true',
        help='Test API connectivity and credentials'
    )
    
    parser.add_argument(
        '--check-price',
        type=str,
        metavar='SYMBOL',
        help='Check current market price for a symbol (e.g., --check-price BTCUSDT)'
    )
    
    parser.add_argument(
        '--account-info',
        action='store_true',
        help='Display account information and balance'
    )
    
    parser.add_argument(
        '--debug',
        action='store_true',
        help='Enable debug logging'
    )
    
    return parser


def test_connection(client: BinanceFuturesClient) -> None:
    """
    Test API connection and display account info.
    
    Args:
        client: Binance client instance
    """
    print("\n🔍 Testing API Connection...\n")
    
    # Test connectivity
    if not client.test_connectivity():
        print("❌ Connectivity test failed!\n")
        sys.exit(1)
    
    # Get account info
    try:
        account = client.get_account_info()
        
        print("="*60)
        print("📊 ACCOUNT INFORMATION")
        print("="*60)
        print(f"  Total Balance:     {account.get('totalWalletBalance', 'N/A')} USDT")
        print(f"  Available Balance: {account.get('availableBalance', 'N/A')} USDT")
        print(f"  Can Trade:         {account.get('canTrade', False)}")
        print(f"  Can Deposit:       {account.get('canDeposit', False)}")
        print(f"  Can Withdraw:      {account.get('canWithdraw', False)}")
        
        positions = account.get('positions', [])
        open_positions = [p for p in positions if float(p.get('positionAmt', 0)) != 0]
        
        if open_positions:
            print(f"\n  Open Positions:    {len(open_positions)}")
            for pos in open_positions[:5]:  # Show first 5
                print(f"    - {pos.get('symbol')}: {pos.get('positionAmt')}")
        
        print("="*60)
        print("\n✅ Connection test successful!\n")
        
    except BinanceClientError as e:
        print(f"❌ Failed to fetch account info: {e}\n")
        sys.exit(1)


def check_price(client: BinanceFuturesClient, symbol: str) -> None:
    """
    Check and display current price for a symbol.
    
    Args:
        client: Binance client instance
        symbol: Trading symbol
    """
    from bot.validators import validate_symbol
    
    try:
        validated_symbol = validate_symbol(symbol)
        price = client.get_current_price(validated_symbol)
        
        print("\n" + "="*60)
        print("💰 CURRENT PRICE")
        print("="*60)
        print(f"  Symbol:  {validated_symbol}")
        print(f"  Price:   ${price:,.2f} USDT")
        print("="*60 + "\n")
        
    except ValidationError as e:
        print(f"\n❌ Validation Error: {e}\n")
        sys.exit(1)
    except BinanceClientError as e:
        print(f"\n❌ API Error: {e}\n")
        sys.exit(1)


def show_account_info(client: BinanceFuturesClient) -> None:
    """
    Display detailed account information.
    
    Args:
        client: Binance client instance
    """
    try:
        account = client.get_account_info()
        
        print("\n" + "="*60)
        print("💼 ACCOUNT INFORMATION")
        print("="*60)
        print(f"  Total Wallet Balance:     {account.get('totalWalletBalance', 'N/A')} USDT")
        print(f"  Available Balance:        {account.get('availableBalance', 'N/A')} USDT")
        print(f"  Total Unrealized Profit:  {account.get('totalUnrealizedProfit', 'N/A')} USDT")
        print(f"  Total Margin Balance:     {account.get('totalMarginBalance', 'N/A')} USDT")
        print(f"\n  Permissions:")
        print(f"    Can Trade:              {account.get('canTrade', False)}")
        print(f"    Can Deposit:            {account.get('canDeposit', False)}")
        print(f"    Can Withdraw:           {account.get('canWithdraw', False)}")
        
        positions = account.get('positions', [])
        open_positions = [p for p in positions if float(p.get('positionAmt', 0)) != 0]
        
        if open_positions:
            print(f"\n  Open Positions ({len(open_positions)}):")
            for pos in open_positions:
                symbol = pos.get('symbol')
                amount = float(pos.get('positionAmt', 0))
                entry_price = float(pos.get('entryPrice', 0))
                unrealized_pnl = float(pos.get('unrealizedProfit', 0))
                
                print(f"\n    {symbol}:")
                print(f"      Position:           {amount}")
                print(f"      Entry Price:        ${entry_price:,.2f}")
                print(f"      Unrealized P&L:     ${unrealized_pnl:,.2f}")
        else:
            print(f"\n  Open Positions:           None")
        
        print("="*60 + "\n")
        
    except BinanceClientError as e:
        print(f"\n❌ Failed to fetch account info: {e}\n")
        sys.exit(1)


def main():
    """Main CLI entry point."""
    print_banner()
    
    parser = create_parser()
    args = parser.parse_args()
    
    # Setup logger with debug if needed
    if args.debug:
        global logger
        logger = setup_logger("cli", debug=True)
        logger.debug("Debug mode enabled")
    
    # Load credentials from environment
    api_key = os.getenv('BINANCE_API_KEY')
    api_secret = os.getenv('BINANCE_API_SECRET')
    
    if not api_key or not api_secret:
        print("❌ ERROR: API credentials not found!")
        print("\nPlease set up your .env file with:")
        print("  BINANCE_API_KEY=your_key")
        print("  BINANCE_API_SECRET=your_secret")
        print("\nSee .env.example for reference.\n")
        sys.exit(1)
    
    # Initialize client
    try:
        client = BinanceFuturesClient(api_key, api_secret)
    except BinanceClientError as e:
        print(f"❌ Failed to initialize client: {e}\n")
        sys.exit(1)
    
    # Handle utility commands
    if args.test:
        test_connection(client)
        sys.exit(0)
    
    if args.check_price:
        check_price(client, args.check_price)
        sys.exit(0)
    
    if args.account_info:
        show_account_info(client)
        sys.exit(0)
    
    # Handle OCO order
    if args.oco:
        if not all([args.symbol, args.side, args.quantity, args.price, args.stop_price, args.stop_limit_price]):
            print("❌ ERROR: OCO orders require:")
            print("  --symbol")
            print("  --side")
            print("  --quantity")
            print("  --price (take-profit price)")
            print("  --stop-price (stop trigger price)")
            print("  --stop-limit-price (stop limit execution price)")
            print("\nExample:")
            print("  python cli.py --symbol BTCUSDT --side BUY --quantity 0.001 --oco \\")
            print("    --price 40000 --stop-price 30000 --stop-limit-price 29900\n")
            sys.exit(1)
        
        try:
            order_manager = OrderManager(client)
            order_manager.place_oco_order(
                symbol=args.symbol,
                side=args.side,
                quantity=args.quantity,
                price=args.price,
                stop_price=args.stop_price,
                stop_limit_price=args.stop_limit_price
            )
            sys.exit(0)
        except (ValidationError, BinanceClientError) as e:
            logger.error(f"OCO order failed: {e}")
            sys.exit(1)
    
    # Validate required arguments for standard order placement
    required_args = ['symbol', 'side', 'type', 'quantity']
    missing_args = [arg for arg in required_args if not getattr(args, arg)]
    
    if missing_args:
        print(f"❌ ERROR: Missing required arguments: {', '.join(missing_args)}\n")
        parser.print_help()
        sys.exit(1)
    
    # Place standard order
    try:
        order_manager = OrderManager(client)
        
        order_manager.place_order(
            symbol=args.symbol,
            side=args.side,
            order_type=args.type,
            quantity=args.quantity,
            price=args.price,
            stop_price=args.stop_price
        )
        
        sys.exit(0)
    
    except (ValidationError, BinanceClientError) as e:
        logger.error(f"Operation failed: {e}")
        sys.exit(1)
    
    except KeyboardInterrupt:
        print("\n\n⚠️  Operation cancelled by user\n")
        sys.exit(1)
    
    except Exception as e:
        logger.error(f"Unexpected error: {e}", exc_info=True)
        print(f"\n❌ Unexpected error: {e}\n")
        sys.exit(1)


if __name__ == "__main__":
    main()