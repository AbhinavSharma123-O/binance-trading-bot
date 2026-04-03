from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceOrderException
from .logging_config import logger

def execute_order(client: Client, symbol: str, side: str, order_type: str, quantity: float, price: float = None, stop_price: float = None):
    params = {
        'symbol': symbol.upper(),
        'side': side.upper(),
        'type': order_type.upper(),
        'quantity': quantity
    }

    if order_type.upper() == 'LIMIT':
        params['price'] = price
        params['timeInForce'] = 'GTC'
        
    if order_type.upper() == 'STOP_MARKET':
        params['stopPrice'] = stop_price
        params['closePosition'] = False

    logger.info(f"Attempting to place {order_type} {side} order for {quantity} {symbol}.")

    try:
        response = client.futures_create_order(**params)
        logger.info(f"Order Successful: {response.get('orderId')}")
        return response
    except BinanceAPIException as e:
        logger.error(f"Binance API Error: {e.status_code} - {e.message}")
        raise
    except BinanceOrderException as e:
        logger.error(f"Binance Order Error: {e.message}")
        raise
    except Exception as e:
        logger.error(f"Unexpected Error: {str(e)}")
        raise
