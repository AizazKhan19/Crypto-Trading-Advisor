from crewai import LLM
from dotenv import load_dotenv
import os

# loading environment variables from .env file

load_dotenv()

# LLM configuration
# temperature = 0.0 , due to this temperature, model become strict and factual when analyzing trading indicators data
llm =LLM(
    model = "gpt-4o-mini",
    api_key = os.getenv("OPENAI_API_KEY"),
    temperature=0.0, 

)