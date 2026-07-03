from crewai import Crew, Agent, Task
from crewai.flow.flow import Flow, start, listen, router, or_
from configuration import llm
from pydantic import BaseModel,ConfigDict
from tools import fetch_crypto_snapshot_tool, calculate_risk_parameters_tool

class TradingStates(BaseModel):
    model_config = ConfigDict(validate_assignment=True)
    close_price : float = 0.0
    coin_symbol: str = ""
    timeframe: str = ""
    analyst_summary: str = ""
    strategy_signal: str = ""
    entry: str = ""
    stop_loss: str = ""
    take_profit: str = ""
    leverage: str = ""



class AnalystStates(BaseModel):
    structured_summary: str
    close_price : float
    
class StrategyStates(BaseModel):
    signal: str

class RiskManagementStates(BaseModel):
    entry: str
    stop_loss: str
    take_profit: str
    leverage: str


class CryptoTradingAdvisorFlow(Flow[TradingStates]):
    @start()
    def take_user_input(self):
        coin = input("Enter the coin symbol (e.g., BTC): ").upper()
        timeframe = input("Enter the timeframe (e.g., 1m, 5m): ")
        self.state.coin_symbol = coin
        self.state.timeframe = timeframe

        print("Coin and timeframe received")

    @listen(take_user_input)
    def Analyst_Agent(self)-> AnalystStates:

        analyzer_agent = Agent(
            role = "Lead Crypto Market Analyst",
            goal = """Analyze the user cryptocurrency market by fetching the lastest market snapshot of the coin on specified timeframe
            and provide the structured summary of coin.""",
            backstory = """

                       You are a highly skilled and experienced cryptocurrency market analyst with 15 years of experience in analyzing the 
                       the cryptocurrency market. You have deep understanding of interpreting technical indicators, and then provide factual
                       and structured summary of the coin market. You are known for your ability to provide clear and concise analysis.""",

            llm = llm,
            tools = [fetch_crypto_snapshot_tool],
            verbose = True

        )

        analysis_task = Task(
            description= f"""
                         Your task is to analyze the cryptocurrency market for {self.state.coin_symbol} on the {self.state.timeframe} timeframe.
                         Fetch the latest market snapshot using the provided tool and provide a structured summary of the coin's market conditions.
                         
                         CRITICAL INSTRUCTIONS:
                         1. Analyze the Close Price, RSI, EMA_9, and EMA_21 values and provide a clear, concise summary in 'structured_summary'.
                         2. Extract the EXACT numeric value of the 'Close' price from the tool's raw dictionary output and put it into the 'close_price' field as a float.
                         
                         STRICT RULES TO FOLLOW:
                         1. Do not give any trading advice or signal. (THIS ONE IS VERY IMPORTANT)
                         2. Only provide a structured summary after analyzing the fetched data from the tool.
                         3. If the tools return None or empty data, you must put 'No Data Available' in 'structured_summary' state and 0.0 in 'close_price'.""",

            expected_output= "Structured summary of the coin's market conditions",
            agent= analyzer_agent,
            output_pydantic= AnalystStates

        )
        
        crew = Crew( agents = [ analyzer_agent], tasks= [ analysis_task], verbose = False)
        analyzer_pydantic_output = crew.kickoff().pydantic
        self.state.analyst_summary = analyzer_pydantic_output.structured_summary
        self.state.close_price = analyzer_pydantic_output.close_price

        print(f"\n Analyzer Agent's Summary: {self.state.analyst_summary}")

    
    @listen(Analyst_Agent)
    def Strategy_Agent(self)-> StrategyStates:
        strategy_agent = Agent(
            role="Crypto Trading Strategist",
            goal="Evaluate technical analysis reports and output strict trade signals based on exact mathematical boundaries.",
            backstory=(
                        """You are a disciplined, emotionless rule-based quantitative trader. 
                        You only look at the exact numbers of EMA_9, EMA_21, and RSI. 
                        You never predict or assume; you only check if the current data fits the strict criteria. 
                        If the data does not perfectly satisfy the LONG or SHORT rules, you do not hesitate to stay out of the market."""
                    ),
            llm=llm,
            verbose=True
        )

        strategy_task = Task(
            description=(
                        f"""You must analyze the technical data provided below and output a strict trade signal:\n"
                        Technical Summary: {self.state.analyst_summary}\n\n"
                        Check these strict rules step-by-step:\n"
                        * **LONG Signal Requirements**: Both conditions must be true: (EMA_9 is greater than EMA_21) AND (RSI is 50 or less).\n"
                        * **SHORT Signal Requirements**: Both conditions must be true: (EMA_9 is less than EMA_21) AND (RSI is 50 or greater).\n"
                        * **Fallback Rule**: If neither the LONG nor SHORT conditions are 100% perfectly matched, you MUST output 'NO_TRADE'.\n\n"
                        CRITICAL: Do not write explanations, summaries, or intro text. Your final output MUST be exactly one of these words: LONG, SHORT, or NO_TRADE.
                        and put that output in 'signal' state only. Do not put any other information in 'signal' state."""
                      ),
            expected_output="A strict trade signal: LONG, SHORT, or NO_TRADE",
            agent=strategy_agent,
            output_pydantic=StrategyStates
        )

        crew = Crew(agents=[strategy_agent], tasks=[strategy_task], verbose=False)
        strategy_pydantic_output = crew.kickoff().pydantic
        self.state.strategy_signal = strategy_pydantic_output.signal

        print(f"\n Strategy Agent's Signal: {self.state.strategy_signal}")

    @listen(Strategy_Agent)
    def Risk_Management_Agent(self) -> RiskManagementStates:
        risk_manager_agent = Agent(
            role="Risk and Capital Manager",
            goal="Calculate exact Entry, Take Profit, and Stop Loss parameters for safe trading execution.",
            backstory=(
                        f"""You are a conservative risk officer. Your main priority is capital protection. "
                        You calculate the exact Entry, Stop Loss, Take Profit, and Leverage values using 'close_price' and 'strategy_signal' states.
                        You always do this using tool provided and not by your own knowledge."""
                        ),
            llm=llm,
            tools = [calculate_risk_parameters_tool],
            verbose=True
        )

        risk_manager_task = Task(
            description= f"""
                        Your task is to calculate the Entry, Stop Loss, Take Profit, and Leverage by using the
                        {self.state.close_price} and {self.state.strategy_signal}.
                        
                        Strict Rules to Follow :

                        1. You always use tool provided to you to calculate Entry, Stop Loss, Take Profit.
                        2. You use your knowledge only to recommend the Leverage but after calculating things in point 1.
                        3. You do not perform calculations using your own knowledge.
                        4. You do not give any other information except the calcuated values.
                        5  When you done calculations, then you must update all the states given below :
                            'entry'  ( calculated entery price will go here )
                            'stop_loss' ( calculated stop loss will go here )
                            'take_profit' (calculated take profit will go here )
                            'leverage' ( recommended leverage will go here )

                        
                        """,
            expected_output= " A structured trading signal advisory including Entry, Stop Loss, Take Profit, and Leverage recommendation.",
            agent= risk_manager_agent,
            output_pydantic=RiskManagementStates

        )

        crew = Crew(agents=[risk_manager_agent], tasks=[risk_manager_task], verbose=False)
        risk_pydantic_output = crew.kickoff().pydantic

        self.state.entry =risk_pydantic_output.entry
        self.state.stop_loss = risk_pydantic_output.stop_loss
        self.state.take_profit = risk_pydantic_output.take_profit
        self.state.leverage = risk_pydantic_output.leverage
        
        print("\n=== FINAL AGENT FLOW OUTPUT ===")
        print(f"Signal: {self.state.strategy_signal} | Entry: {self.state.entry} | SL: {self.state.stop_loss} | TP: {self.state.take_profit} | Leverage: {self.state.leverage}")
    




if __name__ == "__main__":
    flow = CryptoTradingAdvisorFlow()
    flow.kickoff()
    flow.plot()