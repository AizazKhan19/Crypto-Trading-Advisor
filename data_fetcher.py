import ccxt
import pandas as pd
# for indicators calculation
import pandas_ta as ta
import pprint

class CryptoDataPipeline:
    def __init__(self):
        # Bitget exchange connection setting
        self.exchange = ccxt.bitget()

    # fetching data from Bitget exchange
    def get_raw_candles(self, coin_symbol:str, timeframe:str, limit:int=50):
        """
        Fetches raw candle data from Bitget exchange.

        Parameters:
            coin_symbol (str): The symbol of the cryptocurrency (e.g., 'BTC/USDT').
            timeframe (str): The timeframe for the candles (e.g., '1m', '5m', '1h').
            limit (int): The number of candles to fetch (default is 50).
        """

        try:
            # fetching the data
            market_symbol = f"{coin_symbol}/USDT:USDT"
            print(f"Fetching past {limit} candles for {market_symbol} on timeframe {timeframe}...")
            raw_ohlcv = self.exchange.fetch_ohlcv(
                symbol=market_symbol,
                timeframe=timeframe,
                limit=limit
            )

            # converting the data into a pandas DataFrame
            columns = ['Timestamp', 'Open', 'High', 'Low', 'Close', 'Volume']
            df =pd.DataFrame(raw_ohlcv, columns=columns)

            # converting timestamp to readable datetime format
            df['Timestamp'] = pd.to_datetime(df['Timestamp'], unit='ms')

            # Calculation for indicators using pandas_ta
            
            # 1. Calculating RSI ( standard length is 14 )
            df['RSI'] = ta.rsi(df['Close'], length=14)

            # 2. Caluating 9 EMA and 21 EMA
            df['EMA_9'] = ta.ema(df['Close'], length=9)
            df['EMA_21'] = ta.ema(df['Close'], length=21)

            return df      
        
        except Exception as e:
            print(f'Error fetching data: {e}')
            return None
        
    def get_latest_candle(self, coin_symbol:str, timeframe:str):

        """
        Fetches the lastes candle data and convert it into a python dictionary.
        
        Parameters:
            coin_symbol (str): The symbol of the cryptocurrency (e.g., 'BTC/USDT').
            timeframe (str): The timeframe for the candles (e.g., '1m', '5m', '1h').
        """
        df = self.get_raw_candles(coin_symbol=coin_symbol, timeframe=timeframe, limit=50)
        # print(f'Last candle data: {df.iloc[-1]}')

        if df is str or df is None or df.empty:
            
            return None
        
        latest_candle = df.iloc[-1]

        # convert the lastest candle data into a dictionary
        snapshot = {
            "Symbol": f"{coin_symbol}/USDT",
            "Timeframe": timeframe,
            "Timestamp": str(latest_candle['Timestamp']),
            "Close": float(latest_candle['Close']),
            "RSI": round(float(latest_candle['RSI']), 2) if pd.notna(latest_candle['RSI']) else None,
            "EMA_9": round(float(latest_candle['EMA_9']), 2) if pd.notna(latest_candle['EMA_9']) else None,
            "EMA_21": round(float(latest_candle['EMA_21']), 2) if pd.notna(latest_candle['EMA_21']) else None
        }

        return snapshot








# if __name__ == "__main__":

    # pipeline = CryptoDataPipeline()
    
    # coin =input("Enter the coin symbol (e.g., BTC): ").upper()
    # timeframe = input("Enter the timeframe (e.g., 1m, 5m, 1h): ")
    # # df_result = pipeline.get_raw_candles(coin_symbol=coin, timeframe=timeframe)
    # market_snapshot = pipeline.get_latest_candle(coin_symbol=coin, timeframe=timeframe)

    # if market_snapshot :
        # print("\n Data fetched successfully:")
        # print(df_result.tail(5))
        # Sirf check karne ke liye ke naye columns add hue ya nahi
        # print(df_result[['Timestamp', 'Close', 'RSI', 'EMA_9', 'EMA_21']].head(5))
        # print(df_result[['Timestamp', 'Close', 'RSI', 'EMA_9', 'EMA_21']])

        # print(f"\nTotal rows fetched: {len(df_result)}")

        # print("\n=== Data Pipeline Final Output (Ready for CrewAI) ===")
        # pprint.pprint(market_snapshot)
