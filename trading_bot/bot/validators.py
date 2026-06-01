"""
Input validation utilities for trading parameters.
"""

import re
from typing import Tuple, Optional
from bot.logging_config import setup_logger

logger = setup_logger(__name__)


class ValidationError(Exception):
    """Custom exception for validation errors."""
    pass


def validate_symbol(symbol: str) -> str:
    """
    Validate trading symbol format.
    
    Args:
        symbol: Trading pair symbol (e.g., BTCUSDT)
    
    Returns:
        Uppercase symbol
    
    Raises:
        ValidationError: If symbol format is invalid
    """
    if not symbol:
        raise ValidationError("Symbol cannot be empty")
    
    symbol = symbol.upper().strip()
    
    # Check if symbol matches common patterns (e.g., BTCUSDT, ETHUSDT)
    if not re.match(r'^[A-Z]{2,10}USDT?$', symbol):
        raise ValidationError(
            f"Invalid symbol format: {symbol}. "
            "Expected format: BTCUSDT, ETHUSDT, etc."
        )
    
    logger.debug(f"Symbol validated: {symbol}")
    return symbol


def validate_side(side: str) -> str:
    """
    Validate order side.
    
    Args:
        side: Order side (BUY/SELL)
    
    Returns:
        Uppercase side
    
    Raises:
        ValidationError: If side is invalid
    """
    if not side:
        raise ValidationError("Side cannot be empty")
    
    side = side.upper().strip()
    
    if side not in ['BUY', 'SELL']:
        raise ValidationError(
            f"Invalid side: {side}. Must be 'BUY' or 'SELL'"
        )
    
    logger.debug(f"Side validated: {side}")
    return side


def validate_order_type(order_type: str) -> str:
    """
    Validate order type.
    
    Args:
        order_type: Type of order (MARKET/LIMIT/STOP_MARKET/STOP_LIMIT)
    
    Returns:
        Uppercase order type
    
    Raises:
        ValidationError: If order type is invalid
    """
    if not order_type:
        raise ValidationError("Order type cannot be empty")
    
    order_type = order_type.upper().strip()
    
    valid_types = ['MARKET', 'LIMIT', 'STOP_MARKET', 'STOP_LIMIT', 'STOP', 'OCO']
    if order_type not in valid_types:
        raise ValidationError(
            f"Invalid order type: {order_type}. "
            f"Must be one of: {', '.join(valid_types)}"
        )
    
    logger.debug(f"Order type validated: {order_type}")
    return order_type


def validate_quantity(quantity: str) -> float:
    """
    Validate order quantity.
    
    Args:
        quantity: Order quantity as string
    
    Returns:
        Quantity as float
    
    Raises:
        ValidationError: If quantity is invalid
    """
    try:
        qty = float(quantity)
    except (ValueError, TypeError):
        raise ValidationError(
            f"Invalid quantity: {quantity}. Must be a positive number"
        )
    
    if qty <= 0:
        raise ValidationError(
            f"Quantity must be positive, got: {qty}"
        )
    
    logger.debug(f"Quantity validated: {qty}")
    return qty


def validate_price(price: str, required: bool = True) -> Optional[float]:
    """
    Validate order price.
    
    Args:
        price: Order price as string
        required: Whether price is required
    
    Returns:
        Price as float or None
    
    Raises:
        ValidationError: If price is invalid
    """
    if not price or price == 'None':
        if required:
            raise ValidationError("Price is required for this order type")
        return None
    
    try:
        p = float(price)
    except (ValueError, TypeError):
        raise ValidationError(
            f"Invalid price: {price}. Must be a positive number"
        )
    
    if p <= 0:
        raise ValidationError(
            f"Price must be positive, got: {p}"
        )
    
    logger.debug(f"Price validated: {p}")
    return p


def validate_order_params(symbol: str, side: str, order_type: str, 
                         quantity: str, price: str = None) -> Tuple[str, str, str, float, Optional[float]]:
    """
    Validate all order parameters together.
    
    Args:
        symbol: Trading symbol
        side: Order side
        order_type: Order type
        quantity: Order quantity
        price: Order price (optional for MARKET orders)
    
    Returns:
        Tuple of validated parameters
    
    Raises:
        ValidationError: If any parameter is invalid
    """
    logger.info("Validating order parameters...")
    
    validated_symbol = validate_symbol(symbol)
    validated_side = validate_side(side)
    validated_type = validate_order_type(order_type)
    validated_qty = validate_quantity(quantity)
    
    # Price is required ONLY for LIMIT and STOP_LIMIT orders
    # NOT required for MARKET and STOP_MARKET
    price_required = validated_type in ['LIMIT', 'STOP_LIMIT']
    validated_price = validate_price(price, required=price_required)
    
    logger.info("✓ All parameters validated successfully")
    
    return (validated_symbol, validated_side, validated_type, 
            validated_qty, validated_price)