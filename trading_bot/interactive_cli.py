#!/usr/bin/env python3
"""
Interactive CLI for Binance Futures Trading Bot with enhanced UX.
Provides menu-driven interface with validation and user prompts.
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).parent))

from bot.client import BinanceFuturesClient, BinanceClientError
from bot.orders import OrderManager
from bot.validators import ValidationError
from bot.logging_config import setup_logger

load_dotenv()
logger = setup_logger("interactive_cli")


class InteractiveCLI:
    """Interactive command-line interface with enhanced UX."""
    
    def __init__(self, client: BinanceFuturesClient):
        self.client = client
        self.order_manager = OrderManager(client)
    
    def clear_screen(self):
        """Clear terminal screen."""
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def print_banner(self):
        """Print application banner."""
        banner = """
╔═══════════════════════════════════════════════════════════╗
║                                                           ║
║      🚀 BINANCE FUTURES TRADING BOT (TESTNET)            ║
║                                                           ║
║      Interactive Trading Interface                       ║
║      Version 2.0.0 - Enhanced Edition                    ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝
"""
        print(banner)
    
    def print_menu(self):
        """Print main menu."""
        print("\n" + "="*60)
        print("📊 MAIN MENU")
        print("="*60)
        print("  1. Place MARKET Order")
        print("  2. Place LIMIT Order")
        print("  3. Place STOP_MARKET Order")
        print("  4. Place STOP_LIMIT Order")
        print("  5. Place OCO Order (Advanced)")
        print("  6. View Account Info")
        print("  7. Check Current Price")
        print("  8. Test Connection")
        print("  0. Exit")
        print("="*60)
    
    def get_input(self, prompt: str, validator=None, required=True) -> str:
        """
        Get validated user input.
        
        Args:
            prompt: Input prompt
            validator: Validation function
            required: Whether input is required
        
        Returns:
            Validated input
        """
        while True:
            try:
                value = input(f"  {prompt}: ").strip()
                
                if not value and not required:
                    return None
                
                if not value and required:
                    print("  ❌ This field is required. Please try again.\n")
                    continue
                
                if validator:
                    return validator(value)
                
                return value
            
            except ValidationError as e:
                print(f"  ❌ {str(e)}\n")
            except KeyboardInterrupt:
                print("\n\n  ⚠️  Input cancelled\n")
                return None
    
    def place_market_order(self):
        """Interactive MARKET order placement."""
        self.clear_screen()
        self.print_banner()
        
        print("\n📈 PLACE MARKET ORDER")
        print("="*60)
        
        from bot.validators import validate_symbol, validate_side, validate_quantity
        
        symbol = self.get_input("Symbol (e.g., BTCUSDT)", validate_symbol)
        if not symbol:
            return
        
        side = self.get_input("Side (BUY/SELL)", validate_side)
        if not side:
            return
        
        quantity = self.get_input("Quantity", validate_quantity)
        if not quantity:
            return
        
        print("\n  ⏳ Processing order...")
        
        try:
            self.order_manager.place_order(symbol, side, "MARKET", str(quantity))
            input("\n  Press Enter to continue...")
        except Exception as e:
            logger.error(f"Order failed: {e}")
            input("\n  Press Enter to continue...")
    
    def place_limit_order(self):
        """Interactive LIMIT order placement."""
        self.clear_screen()
        self.print_banner()
        
        print("\n📊 PLACE LIMIT ORDER")
        print("="*60)
        
        from bot.validators import validate_symbol, validate_side, validate_quantity, validate_price
        
        symbol = self.get_input("Symbol (e.g., BTCUSDT)", validate_symbol)
        if not symbol:
            return
        
        # Show current price
        try:
            current_price = self.client.get_current_price(symbol)
            print(f"\n  💡 Current {symbol} price: ${current_price:,.2f}\n")
        except:
            pass
        
        side = self.get_input("Side (BUY/SELL)", validate_side)
        if not side:
            return
        
        quantity = self.get_input("Quantity", validate_quantity)
        if not quantity:
            return
        
        price = self.get_input("Limit Price", lambda p: validate_price(p, required=True))
        if not price:
            return
        
        print("\n  ⏳ Processing order...")
        
        try:
            self.order_manager.place_order(symbol, side, "LIMIT", str(quantity), str(price))
            input("\n  Press Enter to continue...")
        except Exception as e:
            logger.error(f"Order failed: {e}")
            input("\n  Press Enter to continue...")
    
    def place_stop_market_order(self):
        """Interactive STOP_MARKET order placement."""
        self.clear_screen()
        self.print_banner()
        
        print("\n🛑 PLACE STOP_MARKET ORDER")
        print("="*60)
        
        from bot.validators import validate_symbol, validate_side, validate_quantity, validate_price
        
        symbol = self.get_input("Symbol (e.g., BTCUSDT)", validate_symbol)
        if not symbol:
            return
        
        # Show current price
        try:
            current_price = self.client.get_current_price(symbol)
            print(f"\n  💡 Current {symbol} price: ${current_price:,.2f}\n")
        except:
            pass
        
        side = self.get_input("Side (BUY/SELL)", validate_side)
        if not side:
            return
        
        quantity = self.get_input("Quantity", validate_quantity)
        if not quantity:
            return
        
        stop_price = self.get_input("Stop Price (trigger)", lambda p: validate_price(p, required=True))
        if not stop_price:
            return
        
        print("\n  ⏳ Processing order...")
        
        try:
            self.order_manager.place_order(symbol, side, "STOP_MARKET", str(quantity), 
                                          stop_price=str(stop_price))
            input("\n  Press Enter to continue...")
        except Exception as e:
            logger.error(f"Order failed: {e}")
            input("\n  Press Enter to continue...")
    
    def place_stop_limit_order(self):
        """Interactive STOP_LIMIT order placement."""
        self.clear_screen()
        self.print_banner()
        
        print("\n🎯 PLACE STOP_LIMIT ORDER")
        print("="*60)
        
        from bot.validators import validate_symbol, validate_side, validate_quantity, validate_price
        
        symbol = self.get_input("Symbol (e.g., BTCUSDT)", validate_symbol)
        if not symbol:
            return
        
        # Show current price
        try:
            current_price = self.client.get_current_price(symbol)
            print(f"\n  💡 Current {symbol} price: ${current_price:,.2f}\n")
        except:
            pass
        
        side = self.get_input("Side (BUY/SELL)", validate_side)
        if not side:
            return
        
        quantity = self.get_input("Quantity", validate_quantity)
        if not quantity:
            return
        
        stop_price = self.get_input("Stop Price (trigger)", lambda p: validate_price(p, required=True))
        if not stop_price:
            return
        
        limit_price = self.get_input("Limit Price (execution)", lambda p: validate_price(p, required=True))
        if not limit_price:
            return
        
        print("\n  ⏳ Processing order...")
        
        try:
            self.order_manager.place_order(symbol, side, "STOP_LIMIT", str(quantity), 
                                          price=str(limit_price), stop_price=str(stop_price))
            input("\n  Press Enter to continue...")
        except Exception as e:
            logger.error(f"Order failed: {e}")
            input("\n  Press Enter to continue...")
    
    def place_oco_order(self):
        """Interactive OCO order placement."""
        self.clear_screen()
        self.print_banner()
        
        print("\n⚡ PLACE OCO ORDER (One-Cancels-Other)")
        print("="*60)
        print("  OCO combines a Take-Profit LIMIT order with a Stop-Loss")
        print("="*60 + "\n")
        
        from bot.validators import validate_symbol, validate_side, validate_quantity, validate_price
        
        symbol = self.get_input("Symbol (e.g., BTCUSDT)", validate_symbol)
        if not symbol:
            return
        
        # Show current price
        try:
            current_price = self.client.get_current_price(symbol)
            print(f"\n  💡 Current {symbol} price: ${current_price:,.2f}\n")
        except:
            pass
        
        side = self.get_input("Side (BUY/SELL)", validate_side)
        if not side:
            return
        
        quantity = self.get_input("Quantity", validate_quantity)
        if not quantity:
            return
        
        tp_price = self.get_input("Take-Profit Price", lambda p: validate_price(p, required=True))
        if not tp_price:
            return
        
        stop_price = self.get_input("Stop-Loss Trigger Price", lambda p: validate_price(p, required=True))
        if not stop_price:
            return
        
        sl_limit = self.get_input("Stop-Loss Limit Price", lambda p: validate_price(p, required=True))
        if not sl_limit:
            return
        
        print("\n  ⏳ Processing OCO order...")
        
        try:
            self.order_manager.place_oco_order(symbol, side, str(quantity), 
                                              str(tp_price), str(stop_price), str(sl_limit))
            input("\n  Press Enter to continue...")
        except Exception as e:
            logger.error(f"OCO order failed: {e}")
            input("\n  Press Enter to continue...")
    
    def view_account_info(self):
        """Display account information."""
        self.clear_screen()
        self.print_banner()
        
        print("\n💼 ACCOUNT INFORMATION")
        print("="*60)
        
        try:
            account = self.client.get_account_info()
            
            print(f"  Total Balance:     {account.get('totalWalletBalance', 'N/A')} USDT")
            print(f"  Available Balance: {account.get('availableBalance', 'N/A')} USDT")
            print(f"  Can Trade:         {account.get('canTrade', False)}")
            print(f"  Can Deposit:       {account.get('canDeposit', False)}")
            print(f"  Can Withdraw:      {account.get('canWithdraw', False)}")
            
            positions = account.get('positions', [])
            if positions:
                print(f"\n  Open Positions:    {len(positions)}")
            
            print("="*60)
            
        except BinanceClientError as e:
            print(f"  ❌ Error: {e}")
        
        input("\n  Press Enter to continue...")
    
    def check_current_price(self):
        """Check current price for a symbol."""
        self.clear_screen()
        self.print_banner()
        
        print("\n💰 CHECK CURRENT PRICE")
        print("="*60)
        
        from bot.validators import validate_symbol
        
        symbol = self.get_input("Symbol (e.g., BTCUSDT)", validate_symbol)
        if not symbol:
            return
        
        try:
            price = self.client.get_current_price(symbol)
            print(f"\n  💵 Current {symbol} price: ${price:,.2f}")
            print("="*60)
        except BinanceClientError as e:
            print(f"  ❌ Error: {e}")
        
        input("\n  Press Enter to continue...")
    
    def test_connection(self):
        """Test API connection."""
        self.clear_screen()
        self.print_banner()
        
        print("\n🔍 TESTING CONNECTION")
        print("="*60)
        
        if self.client.test_connectivity():
            print("  ✅ API connectivity: OK")
        else:
            print("  ❌ API connectivity: FAILED")
        
        print("="*60)
        input("\n  Press Enter to continue...")
    
    def run(self):
        """Main application loop."""
        while True:
            self.clear_screen()
            self.print_banner()
            self.print_menu()
            
            choice = input("\n  Select option (0-8): ").strip()
            
            if choice == '1':
                self.place_market_order()
            elif choice == '2':
                self.place_limit_order()
            elif choice == '3':
                self.place_stop_market_order()
            elif choice == '4':
                self.place_stop_limit_order()
            elif choice == '5':
                self.place_oco_order()
            elif choice == '6':
                self.view_account_info()
            elif choice == '7':
                self.check_current_price()
            elif choice == '8':
                self.test_connection()
            elif choice == '0':
                print("\n  👋 Thank you for using the trading bot!\n")
                break
            else:
                print("\n  ❌ Invalid option. Please try again.")
                input("\n  Press Enter to continue...")


def main():
    """Main entry point."""
    # Load credentials
    api_key = os.getenv('BINANCE_API_KEY')
    api_secret = os.getenv('BINANCE_API_SECRET')
    
    if not api_key or not api_secret:
        print("\n❌ ERROR: API credentials not found!")
        print("\nPlease set up your .env file with:")
        print("  BINANCE_API_KEY=your_key")
        print("  BINANCE_API_SECRET=your_secret\n")
        sys.exit(1)
    
    try:
        client = BinanceFuturesClient(api_key, api_secret)
        cli = InteractiveCLI(client)
        cli.run()
    except KeyboardInterrupt:
        print("\n\n  ⚠️  Application interrupted by user\n")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Application error: {e}", exc_info=True)
        print(f"\n❌ Application error: {e}\n")
        sys.exit(1)


if __name__ == "__main__":
    main()