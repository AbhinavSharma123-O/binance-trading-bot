def validate_inputs(symbol: str, side: str, order_type: str, quantity: float, price: float = None, stop_price: float = None):
    valid_sides = ['BUY', 'SELL']
    valid_types = ['MARKET', 'LIMIT', 'STOP_MARKET']

    if side.upper() not in valid_sides:
        raise ValueError(f"Invalid side. Must be one of {valid_sides}")
    
    if order_type.upper() not in valid_types:
        raise ValueError(f"Invalid order type. Must be one of {valid_types}")
        
    if quantity <= 0:
        raise ValueError("Quantity must be greater than 0.")

    if order_type.upper() == 'LIMIT' and (price is None or price <= 0):
        raise ValueError("A valid positive price is required for LIMIT orders.")
        
    if order_type.upper() == 'STOP_MARKET' and (stop_price is None or stop_price <= 0):
        raise ValueError("A valid positive stop_price is required for STOP_MARKET orders.")
        
    return True
