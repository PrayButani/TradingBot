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
    if order_type not in ["MARKET", "LIMIT", "STOP_MARKET"]:
        raise ValueError("Order type must be 'MARKET', 'LIMIT', or 'STOP_MARKET'.")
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

def validate_stop_price(stop_price: float, order_type: str) -> float:
    if order_type.upper() == "STOP_MARKET":
        if stop_price is None or stop_price <= 0:
            raise ValueError("A valid stop price strictly greater than 0 is required for STOP_MARKET orders.")
        return float(stop_price)
    return None
