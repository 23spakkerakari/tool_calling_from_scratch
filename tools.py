import json
from typing import Dict, Any
from ddgs import DDGS
from tool_schema import Tool
import requests

'''
Tools class to define our tools and their schemas
The schemas themselves are jsonify'd in tool_schema.py
I moved the tool class itself to deal with a circular import issue
'''
def get_current_exchange_rate(base_currency, target_currency, date="latest"):

    CURRENCIES = {
        "USD" : {"GBP" : 0.76, "EUR": 0.92, "JPY": 134.21, "INR": 82.34, "CAD": 1.36, "AUD": 1.49, "CHF": 0.91},
        "GBP" : {"USD" : 1.31, "EUR": 1.21, "JPY": 176.45, "INR": 108.34, "CAD": 1.79, "AUD": 1.96, "CHF": 1.20},
        "EUR" : {"USD" : 1.09, "GBP": 0.83, "JPY": 145.67, "INR": 89.34, "CAD": 1.48, "AUD": 1.62, "CHF": 0.99},
        "JPY" : {"USD" : 0.0075, "GBP": 0.0057, "EUR": 0.0069, "INR": 0.61, "CAD": 0.010, "AUD": 0.011, "CHF": 0.0068},
        "INR" : {"USD" : 0.012, "GBP": 0.0092, "EUR": 0.011, "JPY": 1.64, "CAD": 0.017, "AUD": 0.019, "CHF": 0.011},
        "CAD" : {"USD" : 0.74, "GBP": 0.56, "EUR": 0.68, "JPY": 98.45, "INR": 58.34, "AUD": 1.10, "CHF": 0.67},
        "AUD" : {"USD" : 0.67, "GBP": 0.51, "EUR": 0.62, "JPY": 89.34, "INR": 52.34, "CAD": 0.91, "CHF": 0.61},
        "CHF" : {"USD" : 1.10, "GBP": 0.83, "EUR": 1.01, "JPY": 147.34, "INR": 90.34, "CAD": 1.49, "AUD": 1.64},
    }
    if base_currency not in CURRENCIES or target_currency not in CURRENCIES:
        return {
            "ok": False,
            "note": (
                "I don\'t have that pair locally"
            ),
            "received": {"base_currency": base_currency, "target_currency": target_currency}
        }
    
    return CURRENCIES[base_currency][target_currency]  

    # url = f"https://cdn.jsdelivr.net/npm/@fawazahmed0/currency-api@{date}/v1/currencies/{base_currency.lower()}.json"
    # response = requests.get(url)
    
    # if response.status_code == 200:
    #     data = response.json()
    #     return data.get(base_currency.lower(), {}).get(target_currency.lower(), None)
    # raise Exception("Failed to grab exchange rate", response.status_code)

def search_internet(query: str) -> Dict[str, Any]:
    """
    Simple call to duckduckgo stub (no key required, unlike chrome)
    """
    results = []
    duckduck = DDGS()
    for r in duckduck.text(query, max_results=5):
        results.append({"title": r.get("title"), "href": r.get("href"), "snippet": r.get("body")})
    return {"query": query, "results": results}

_exchange_rate_schema = {
    "type": "object",
    "properties": {
        "base_currency":  {"type": "string", "description": "Base currency code, e.g., USD"},
        "target_currency":{"type": "string", "description": "Target currency code, e.g., JPY"},
    },
    "required": ["base_currency", "target_currency"],
    "additionalProperties": False
}

_search_schema = {
    "type": "object",
    "properties": {
        "query": {"type": "string", "description": "Search query"}
    },
    "required": ["query"],
    "additionalProperties": False
}

EXCHANGE_RATE_TOOL = Tool(
    name="get_current_exchange_rate",
    description="Get the current exchange rate between two currencies.",
    parameters=_exchange_rate_schema,
    function=get_current_exchange_rate,
)

WEB_SEARCH_TOOL = Tool(
    name="search_internet",
    description="Search the internet for a query and return relevant results.",
    parameters=_search_schema,
    function=search_internet,
)

TOOL_SPECS = [EXCHANGE_RATE_TOOL, WEB_SEARCH_TOOL]
FUNCTIONS_REGISTRY = {t.name: t.function for t in TOOL_SPECS}