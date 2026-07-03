from crewai.tools import tool
from data_fetcher import CryptoDataPipeline

# initialize the data pipeline
pipeline = CryptoDataPipeline()


@tool("Fetch Latest Market Crypto Snapshot")
def fetch_crypto_snapshot_tool(coin_symbol: str, timeframe: str) -> str:
    """
    Useful to fetch the latest real-time market candlestick data snapshot for a specific coin and timeframe.
    It returns the Close Price, RSI, EMA_9, and EMA_21 values as a dictionary string.
    Input example: coin_symbol="BTC", timeframe="15m"
    """
    # Safety Check: Coin symbol ko hamesha uppercase mein convert karna hamari pipeline ke liye zaroori hai
    coin_symbol = coin_symbol.upper()
    
    snapshot = pipeline.get_latest_candle(coin_symbol=coin_symbol, timeframe=timeframe)
    
    if snapshot is None:
        return "Error: Could not fetch data from Bitget. Please check the symbol or timeframe."
        
    # CrewAI tools hamesha output ko String format mein behtar samajhte hain
    return str(snapshot)

@tool("Calculate Trading Risk Parameters")
def calculate_risk_parameters_tool(close_price: float, strategy_signal: str) -> str:
    """
    Useful to calculate exact mathematical Entry, Stop Loss (1%), Take Profit (2%), and Leverage (3x)
    based on the locked global close price and the strategy trade signal.
    """
    signal = strategy_signal.strip().upper()
    
    if signal == "NO_TRADE" or close_price == 0.0:
        return str({"entry": "NONE", "stop_loss": "NONE", "take_profit": "NONE", "leverage": "NONE"})
        
    entry = round(close_price, 2)
    leverage = "3x"

    if signal == "LONG":
        stop_loss = round(entry * 0.99, 2)
        take_profit = round(entry * 1.02, 2)
    elif signal == "SHORT":
        stop_loss = round(entry * 1.01, 2)
        take_profit = round(entry * 0.98, 2)
    else:
        return str({"entry": "NONE", "stop_loss": "NONE", "take_profit": "NONE", "leverage": "NONE"})

    return str({
        "entry": str(entry),
        "stop_loss": str(stop_loss),
        "take_profit": str(take_profit),
        "leverage": leverage
    })