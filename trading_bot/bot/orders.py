"""
Order placement logic and formatting utilities.
Supports MARKET, LIMIT, STOP_MARKET, STOP_LIMIT, and OCO orders.
"""

from typing import Dict, Any, Optional
from bot.client import BinanceFuturesClient, BinanceClientError
from bot.validators import validate_order_params, ValidationError, validate_price
from bot.logging_config import setup_logger

logger = setup_logger(__name__)


class OrderManager:
    """
    Manages order placement and formatting with support for advanced order types.
    """
    
    def __init__(self, client: BinanceFuturesClient):
        """
        Initialize OrderManager.
        
        Args:
            client: Binance Futures client instance
        """
        self.client = client
        logger.info("OrderManager initialized")
    
    def print_order_summary(self, symbol: str, side: str, order_type: str,
                           quantity: float, price: Optional[float] = None,
                           stop_price: Optional[float] = None,
                           take_profit: Optional[float] = None,
                           stop_loss: Optional[float] = None) -> None:
        """
        Print formatted order request summary.
        
        Args:
            symbol: Trading symbol
            side: Order side
            order_type: Order type
            quantity: Order quantity
            price: Order price
            stop_price: Stop price
            take_profit: Take profit price (for OCO)
            stop_loss: Stop loss price (for OCO)
        """
        print("\n" + "="*60)
        print("📋 ORDER REQUEST SUMMARY")
        print("="*60)
        print(f"  Symbol:       {symbol}")
        print(f"  Side:         {side}")
        print(f"  Type:         {order_type}")
        print(f"  Quantity:     {quantity}")
        
        if price:
            print(f"  Price:        {price}")
        if stop_price:
            print(f"  Stop Price:   {stop_price}")
        if take_profit:
            print(f"  Take Profit:  {take_profit}")
        if stop_loss:
            print(f"  Stop Loss:    {stop_loss}")
        
        print("="*60 + "\n")
        
        logger.info(f"Order Summary: {order_type} {side} {quantity} {symbol} @ {price or 'MARKET'}")
    
    def print_order_response(self, response: Dict[str, Any]) -> None:
        """
        Print formatted order response.
        
        Args:
            response: Order response from API
        """
        print("\n" + "="*60)
        print("✅ ORDER RESPONSE")
        print("="*60)
        
        # Handle OCO order response (contains multiple orders)
        if isinstance(response, dict) and 'orderReports' in response:
            print(f"  OCO Order List ID: {response.get('orderListId')}")
            print(f"  Symbol:            {response.get('symbol')}")
            print(f"  Status:            {response.get('listOrderStatus')}")
            print("\n  Orders:")
            for idx, order in enumerate(response.get('orderReports', []), 1):
                print(f"    Order {idx}:")
                print(f"      Order ID:    {order.get('orderId')}")
                print(f"      Type:        {order.get('type')}")
                print(f"      Price:       {order.get('price', 'N/A')}")
                print(f"      Stop Price:  {order.get('stopPrice', 'N/A')}")
        else:
            print(f"  Order ID:     {response.get('orderId')}")
            print(f"  Symbol:       {response.get('symbol')}")
            print(f"  Status:       {response.get('status')}")
            print(f"  Side:         {response.get('side')}")
            print(f"  Type:         {response.get('type')}")
            print(f"  Quantity:     {response.get('origQty')}")
            print(f"  Executed:     {response.get('executedQty', '0')}")
            
            if response.get('avgPrice'):
                print(f"  Avg Price:    {response.get('avgPrice')}")
            
            if response.get('price'):
                print(f"  Price:        {response.get('price')}")
            
            if response.get('stopPrice'):
                print(f"  Stop Price:   {response.get('stopPrice')}")
            
            print(f"  Time:         {response.get('updateTime')}")
        
        print("="*60 + "\n")
        
        logger.info(f"Order Response: {response}")
    
    def place_order(self, symbol: str, side: str, order_type: str,
                   quantity: str, price: Optional[str] = None,
                   stop_price: Optional[str] = None) -> Dict[str, Any]:
        """
        Validate and place a standard order (MARKET, LIMIT, STOP_MARKET, STOP_LIMIT).
        
        Args:
            symbol: Trading symbol
            side: Order side
            order_type: Order type
            quantity: Order quantity
            price: Order price
            stop_price: Stop price
        
        Returns:
            Order response
        
        Raises:
            ValidationError: If validation fails
            BinanceClientError: If order placement fails
        """
        try:
            # Validate parameters
            validated = validate_order_params(symbol, side, order_type, quantity, price)
            v_symbol, v_side, v_type, v_qty, v_price = validated
            
            # Convert stop price if provided
            v_stop_price = None
            if stop_price:
                v_stop_price = validate_price(stop_price, required=True)
            
            # Print order summary
            self.print_order_summary(v_symbol, v_side, v_type, v_qty, v_price, v_stop_price)
            
            # Place order
            logger.info("Submitting order to Binance...")
            response = self.client.place_order(
                symbol=v_symbol,
                side=v_side,
                order_type=v_type,
                quantity=v_qty,
                price=v_price,
                stop_price=v_stop_price
            )
            
            # Print response
            self.print_order_response(response)
            
            print("✅ SUCCESS: Order placed successfully!\n")
            logger.info("Order placement completed successfully")
            
            return response
        
        except ValidationError as e:
            error_msg = f"Validation Error: {str(e)}"
            print(f"\n❌ {error_msg}\n")
            logger.error(error_msg)
            raise
        
        except BinanceClientError as e:
            error_msg = f"Order Failed: {str(e)}"
            print(f"\n❌ {error_msg}\n")
            logger.error(error_msg)
            raise
        
        except Exception as e:
            error_msg = f"Unexpected Error: {str(e)}"
            print(f"\n❌ {error_msg}\n")
            logger.error(error_msg, exc_info=True)
            raise
    
    def place_oco_order(self, symbol: str, side: str, quantity: str,
                       price: str, stop_price: str, stop_limit_price: str) -> Dict[str, Any]:
        """
        Place an OCO (One-Cancels-Other) order.
        Combines a LIMIT order with a STOP_LIMIT order.
        
        Args:
            symbol: Trading symbol
            side: Order side (BUY/SELL)
            quantity: Order quantity
            price: Limit order price (take profit)
            stop_price: Stop trigger price
            stop_limit_price: Stop limit order price
        
        Returns:
            OCO order response
        """
        try:
            # Validate all parameters
            from bot.validators import validate_symbol, validate_side, validate_quantity
            
            v_symbol = validate_symbol(symbol)
            v_side = validate_side(side)
            v_qty = validate_quantity(quantity)
            v_price = validate_price(price, required=True)
            v_stop_price = validate_price(stop_price, required=True)
            v_stop_limit = validate_price(stop_limit_price, required=True)
            
            # Print summary
            self.print_order_summary(
                v_symbol, v_side, "OCO", v_qty,
                price=v_price,
                stop_price=v_stop_price,
                take_profit=v_price,
                stop_loss=v_stop_limit
            )
            
            logger.info("Submitting OCO order to Binance...")
            response = self.client.place_oco_order(
                symbol=v_symbol,
                side=v_side,
                quantity=v_qty,
                price=v_price,
                stop_price=v_stop_price,
                stop_limit_price=v_stop_limit
            )
            
            self.print_order_response(response)
            
            print("✅ SUCCESS: OCO order placed successfully!\n")
            logger.info("OCO order placement completed successfully")
            
            return response
        
        except Exception as e:
            error_msg = f"OCO Order Failed: {str(e)}"
            print(f"\n❌ {error_msg}\n")
            logger.error(error_msg, exc_info=True)
            raise