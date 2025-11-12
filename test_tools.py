import pytest
import json, sys
from tools import get_current_exchange_rate, search_internet
from agent import Agent
from tools import EXCHANGE_RATE_TOOL
from openai import OpenAI
import os
from dotenv import load_dotenv

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_KEY"))
agent = Agent([EXCHANGE_RATE_TOOL])
EXCHANGE_RATE_TOOL_SPEC = {
    "type": "function",
    "function": {
        "name": EXCHANGE_RATE_TOOL.name,
        "description": EXCHANGE_RATE_TOOL.description,
        "parameters": EXCHANGE_RATE_TOOL.parameters,
    }
}


def test_get_current_exchange_rate_valid():
    '''
    ground-truth testing currencies; bare-bones -- nothing crazy
    '''
    rate = get_current_exchange_rate("USD", "JPY")
    assert isinstance(rate, (int, float))
    assert rate > 0


def test_llm_exchange_rates():
    '''
    ensuring that our LLM call is hitting the right currency markers every time
    '''
    prompt = "What is a euro worth in London"
    # msg = Message(role=Role.USER, content=prompt)
    response = client.chat.completions.create(
        model = "gpt-4o", 
        messages =[
            {"role": "system", "content": agent.llm_prompt()},
            {"role": "user", "content": prompt}  # <- must be a string
        ], 
        tools = [EXCHANGE_RATE_TOOL_SPEC],
    )
    response_msg = response.choices[0].message    
    tool_call_args = json.loads(response_msg.tool_calls[0].function.arguments)
    base_c, target_c = tool_call_args["base_currency"], tool_call_args["target_currency"]
    
    assert base_c == "EUR"
    assert target_c == "GBP"
    # rate = get_current_exchange_rate("")

def test_llm_exchange_rates_2():
    '''
    ensuring that our LLM call is hitting the right currency markers every time (2nd time)
    '''
    prompt = "How many rupees can I get for a Japanese Yen"
    # msg = Message(role=Role.USER, content=prompt)
    response = client.chat.completions.create(
        model = "gpt-4o", 
        messages =[
            {"role": "system", "content": agent.llm_prompt()},
            {"role": "user", "content": prompt}  # <- must be a string
        ], 
        tools = [EXCHANGE_RATE_TOOL_SPEC],
    )
    response_msg = response.choices[0].message    
    tool_call_args = json.loads(response_msg.tool_calls[0].function.arguments)
    base_c, target_c = tool_call_args["base_currency"], tool_call_args["target_currency"]
    
    assert base_c == "JPY"
    assert target_c == "INR"

def test_llm_exchange_rates_nah():
    '''
    assuming that it runs for currencies that aren't present 
    '''
    prompt = "How many somalian dollars can I get for a Japanese Yen"
    # msg = Message(role=Role.USER, content=prompt)
    response = client.chat.completions.create(
        model = "gpt-4o", 
        messages =[
            {"role": "system", "content": agent.llm_prompt()},
            {"role": "user", "content": prompt}  # <- must be a string
        ], 
        tools = [EXCHANGE_RATE_TOOL_SPEC],
    )
    response_msg = response.choices[0].message.tool_calls[0]
    func_name = response_msg.function.name
    args = json.loads(response_msg.function.arguments)
    assert func_name == "get_current_exchange_rate"
    base_c, target_c = args["base_currency"], args["target_currency"]
    
    assert base_c == "JPY"
    assert target_c == "SOS"

def test_llm_exchange_rates():
    '''
    ensuring that our LLM call is hitting the right currency markers every time -(3rd time)
    '''
    prompt = "Which dollar is worth more, Canadian or US?"
    # msg = Message(role=Role.USER, content=prompt)
    response = client.chat.completions.create(
        model = "gpt-4o", 
        messages =[
            {"role": "system", "content": agent.llm_prompt()},
            {"role": "user", "content": prompt}  # <- must be a string
        ], 
        tools = [EXCHANGE_RATE_TOOL_SPEC],
    )
    response_msg = response.choices[0].message    
    tool_call_args = json.loads(response_msg.tool_calls[0].function.arguments)
    base_c, target_c = tool_call_args["base_currency"], tool_call_args["target_currency"]
    
    allowed = {"CAD", "USD"}
    assert base_c in allowed
    assert target_c in allowed

def test_get_current_exchange_rate_invalid():
    assert not get_current_exchange_rate("XXX", "USD")["ok"] 

def test_search_internet_monkeypatched(monkeypatch):

    #monkey_patch testing API just for test queries
    class Mock:
        def text(self, query, max_results=5):
            yield {"title": "T1", "href": "https://example.com/1", "body": "snippet1"}
            yield {"title": "T2", "href": "https://example.com/2", "body": "snippet2"}

    monkeypatch.setattr("tools.DDGS", Mock)
    out = search_internet("test query")
    assert out["query"] == "test query"
    assert isinstance(out["results"], list)
    assert out["results"][0]["title"] == "T1"

def run_tests():
    return pytest.main([__file__, '-v'])

# def main():
#     test_llm_exchange_rates_nah()

if __name__ == '__main__':
    # main()
    sys.exit(run_tests())
