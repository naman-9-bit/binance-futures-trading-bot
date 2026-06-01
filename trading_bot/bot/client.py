"""
Binance Futures Testnet API client wrapper.
Handles authentication, request signing, and API interactions.
Supports MARKET, LIMIT, STOP_MARKET, STOP_LIMIT, and OCO orders.
"""

import hashlib
import hmac
import time
from typing import Dict, Any, Optional
from urllib.parse import urlencode
import requests
from bot.logging_config import setup_logger

logger = setup_logger(__name__)


class BinanceClientError(Exception):
    """Custom exception for Binance API errors."""
    pass


class BinanceFuturesClient:
    """
    Client for interacting with Binance Futures Testnet API.
    """
    
    BASE_URL = "https://testnet.binancefuture.com"
    
    def __init__(self, api_key: str, api_secret: str):
        """
        Initialize Binance Futures client.
        
        Args:
            api_key: Binance API key
            api_secret: Binance API secret
        """
        if not api_key or not api_secret:
            raise BinanceClientError("API key and secret are required")
        
        self.api_key = api_key
        self.api_secret = api_secret
        self.session = requests.Session()
        self.session.headers.update({
            'X-MBX-APIKEY': self.api_key,
            'Content-Type': 'application/json'
        })
        
        logger.info("Binance Futures client initialized")
        logger.debug(f"API Key: {api_key[:8]}...{api_key[-4:]}")
    
    def _generate_signature(self, params: Dict[str, Any]) -> str:
        """
        Generate HMAC SHA256 signature for request.
        
        Args:
            params: Request parameters
        
        Returns:
            Hex-encoded signature
        """
        query_string = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode('utf-8'),
            query_string.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()
        
        logger.debug(f"Generated signature for params: {list(params.keys())}")
        return signature
    
    def _request(self, method: str, endpoint: str, signed: bool = False, 
                 **params) -> Dict[str, Any]:
        """
        Make HTTP request to Binance API.
        
        Args:
            method: HTTP method (GET, POST, etc.)
            endpoint: API endpoint
            signed: Whether request requires signature
            **params: Request parameters
        
        Returns:
            JSON response
        
        Raises:
            BinanceClientError: If request fails
        """
        url = f"{self.BASE_URL}{endpoint}"
        
        if signed:
            params['timestamp'] = int(time.time() * 1000)
            params['signature'] = self._generate_signature(params)
        
        logger.debug(f"{method} {endpoint} | Params: {params}")
        
        try:
            response = self.session.request(method, url, params=params, timeout=10)
            
            logger.debug(f"Response Status: {response.status_code}")
            logger.debug(f"Response Body: {response.text[:500]}")
            
            # Check for HTTP errors
            if response.status_code != 200:
                error_data = response.json() if response.text else {}
                error_msg = error_data.get('msg', 'Unknown error')
                error_code = error_data.get('code', response.status_code)
                
                raise BinanceClientError(
                    f"API Error [{error_code}]: {error_msg}"
                )
            
            return response.json()
        
        except requests.exceptions.Timeout:
            logger.error("Request timeout")
            raise BinanceClientError("Request timeout - check your internet connection")
        
        except requests.exceptions.ConnectionError:
            logger.error("Connection error")
            raise BinanceClientError("Connection error - cannot reach Binance API")
        
        except requests.exceptions.RequestException as e:
            logger.error(f"Request failed: {str(e)}")
            raise BinanceClientError(f"Request failed: {str(e)}")
    
    def test_connectivity(self) -> bool:
        """
        Test API connectivity.
        
        Returns:
            True if connected successfully
        """
        try:
            self._request('GET', '/fapi/v1/ping')
            logger.info("✓ API connectivity test passed")
            return True
        except BinanceClientError as e:
            logger.error(f"✗ API connectivity test failed: {e}")
            return False
    
    def get_exchange_info(self, symbol: Optional[str] = None) -> Dict[str, Any]:
        """
        Get exchange trading rules and symbol information.
        
        Args:
            symbol: Optional symbol to filter
        
        Returns:
            Exchange info
        """
        params = {}
        if symbol:
            params['symbol'] = symbol
        
        logger.info("Fetching exchange information...")
        return self._request('GET', '/fapi/v1/exchangeInfo', **params)
    
    def get_account_info(self) -> Dict[str, Any]:
        """
        Get account information.
        
        Returns:
            Account data
        """
        logger.info("Fetching account information...")
        return self._request('GET', '/fapi/v2/account', signed=True)
    
    def get_current_price(self, symbol: str) -> float:
        """
        Get current market price for a symbol.
        
        Args:
            symbol: Trading symbol
        
        Returns:
            Current price
        """
        logger.info(f"Fetching current price for {symbol}...")
        response = self._request('GET', '/fapi/v1/ticker/price', symbol=symbol)
        return float(response.get('price', 0))
    
    def place_order(self, symbol: str, side: str, order_type: str, 
                   quantity: float, price: Optional[float] = None,
                   stop_price: Optional[float] = None) -> Dict[str, Any]:
        """
        Place an order on Binance Futures.
        
        Args:
            symbol: Trading symbol
            side: BUY or SELL
            order_type: MARKET, LIMIT, STOP_MARKET, or STOP_LIMIT
            quantity: Order quantity
            price: Limit price (required for LIMIT and STOP_LIMIT orders)
            stop_price: Stop price (required for STOP orders)
        
        Returns:
            Order response data
        
        Raises:
            BinanceClientError: If order placement fails
        """
        params = {
            'symbol': symbol,
            'side': side,
            'type': order_type,
            'quantity': quantity,
        }
        
        # Add price for LIMIT and STOP_LIMIT orders
        if order_type in ['LIMIT', 'STOP_LIMIT']:
            if price is None:
                raise BinanceClientError(f"Price is required for {order_type} orders")
            params['price'] = price
            params['timeInForce'] = 'GTC'  # Good Till Cancel
        
        # Add stop price for STOP orders
        if order_type in ['STOP_MARKET', 'STOP_LIMIT', 'STOP']:
            if stop_price is None:
                raise BinanceClientError(f"Stop price is required for {order_type} orders")
            params['stopPrice'] = stop_price
        
        logger.info(f"Placing {order_type} {side} order for {quantity} {symbol}")
        
        response = self._request('POST', '/fapi/v1/order', signed=True, **params)
        
        logger.info(f"✓ Order placed successfully | Order ID: {response.get('orderId')}")
        
        return response
    
    def place_oco_order(self, symbol: str, side: str, quantity: float,
                       price: float, stop_price: float, stop_limit_price: float) -> Dict[str, Any]:
        """
        Place an OCO (One-Cancels-Other) order.
        Note: OCO orders might not be available on Futures Testnet.
        This is implemented for demonstration purposes.
        
        Args:
            symbol: Trading symbol
            side: BUY or SELL
            quantity: Order quantity
            price: Limit order price (take profit)
            stop_price: Stop trigger price
            stop_limit_price: Stop limit order price
        
        Returns:
            OCO order response
        """
        params = {
            'symbol': symbol,
            'side': side,
            'quantity': quantity,
            'price': price,
            'stopPrice': stop_price,
            'stopLimitPrice': stop_limit_price,
            'stopLimitTimeInForce': 'GTC'
        }
        
        logger.info(f"Placing OCO order for {quantity} {symbol}")
        logger.warning("OCO orders may not be supported on Futures Testnet - attempting...")
        
        try:
            # Note: Binance Futures may not support OCO orders
            # This is for demonstration - will place two separate orders if OCO fails
            response = self._request('POST', '/fapi/v1/order/oco', signed=True, **params)
            logger.info("✓ OCO order placed successfully")
            return response
        except BinanceClientError as e:
            logger.warning(f"OCO order failed: {e}")
            logger.info("Falling back to placing two separate orders...")
            
            # Place take-profit limit order
            tp_order = self.place_order(symbol, side, 'LIMIT', quantity, price)
            
            # Place stop-loss order
            sl_order = self.place_order(symbol, side, 'STOP_MARKET', quantity, stop_price=stop_price)
            
            return {
                'orderListId': f"manual_oco_{int(time.time())}",
                'symbol': symbol,
                'listOrderStatus': 'EXECUTING',
                'orderReports': [tp_order, sl_order]
            }