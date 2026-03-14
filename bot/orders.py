import logging
from typing import Optional, Dict, Any
from bot.client import BinanceFuturesClient

logger = logging.getLogger(__name__)

def place_order(client: BinanceFuturesClient, symbol: str, side: str, order_type: str, quantity: float, price: Optional[float] = None, stop_price: Optional[float] = None) -> Dict[str, Any]:
    logger.info(f"Initiating order request - Symbol: {symbol}, Side: {side}, Type: {order_type}, Qty: {quantity}, Price: {price if price else 'MARKET'}, Stop Price: {stop_price}")
    
    try:
        response = client.post_order(symbol=symbol, side=side, order_type=order_type, quantity=quantity, price=price, stop_price=stop_price)
        
        logger.info(
            f"Order successful. OrderID: {response.get('orderId')}, "
            f"Status: {response.get('status')}, "
            f"Executed Qty: {response.get('executedQty')}, "
            f"Average Price: {response.get('avgPrice')}"
        )
        return response
    except Exception as e:
        logger.error(f"Order failed: {str(e)}")
        raise
