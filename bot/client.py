import time
import hmac
import hashlib
import requests
from urllib.parse import urlencode

class BinanceFuturesClient:
    BASE_URL = "https://testnet.binancefuture.com"

    def __init__(self, api_key: str, api_secret: str):
        self.api_key = api_key
        self.api_secret = api_secret
        self.session = requests.Session()
        self.session.headers.update({
            "X-MBX-APIKEY": self.api_key
        })

    def _sign(self, params: dict) -> str:
        query_string = urlencode(params)
        return hmac.new(
            self.api_secret.encode('utf-8'),
            query_string.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()

    def _request(self, method: str, endpoint: str, signed: bool = False, **kwargs):
        url = f"{self.BASE_URL}{endpoint}"
        params = kwargs.get('params', {})
        
        if signed:
            params['timestamp'] = int(time.time() * 1000)
            # Filter out None values to prevent API parsing errors
            params = {k: v for k, v in params.items() if v is not None}
            params['signature'] = self._sign(params)
            kwargs['params'] = params
            
        response = self.session.request(method, url, **kwargs)
        if response.status_code >= 400:
            error_data = response.json()
            raise Exception(f"Binance API Error: {error_data.get('msg', response.text)} (Code: {error_data.get('code', 'N/A')})")
        return response.json()

    def post_order(self, symbol: str, side: str, order_type: str, quantity: float, price: float = None, stop_price: float = None):
        params = {
            "symbol": symbol.upper(),
            "side": side.upper(),
            "type": order_type.upper(),
            "quantity": quantity
        }
        
        endpoint = "/fapi/v1/order"
        if order_type.upper() == "LIMIT":
            params["price"] = price
            params["timeInForce"] = "GTC"  # 'Good Till Canceled' required for testnet limit orders
        elif order_type.upper() == "STOP_MARKET":
            params["algoType"] = "CONDITIONAL"
            params["type"] = "STOP_MARKET"
            params["triggerPrice"] = stop_price
            endpoint = "/fapi/v1/algoOrder"
            
        return self._request("POST", endpoint, signed=True, params=params)

    def get_account_balance(self):
        return self._request("GET", "/fapi/v2/balance", signed=True)
