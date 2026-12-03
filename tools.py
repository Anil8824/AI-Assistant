from datetime import datetime
import json
from Utilities.utilities import log 
import requests

def get_current_time():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def get_city_weather(city):
    url = f"https://wttr.in/{city}?format=3"
    response = requests.get(url,timeout=10)
    response.raise_for_status()  # Raise an exception for HTTP errors if status code is not 200
    return response.text
    
def get_user_city():
    return "Banglore"   


#TOOLS = [{}, {}, {}]    --> multiple tools ka aaray aise define krte h
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "Return the current date and time as a formatted string",
            "parameters": {"type": "object", "properties": {}}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_city_weather",
            "description": "Return the current weather of a given city",
            "parameters": {
                "type": "object", 
                "properties": {
                    "city": {
                       "type": "string",
                       "description": "The name of the city to get the weather for"
                    }
                },
                "required": ["city"]
            }
        }   
    },
    
    {
        "type": "function",
        "function": {
            "name": "get_user_city",
            "description": "Return the city where the user lives , use this when user says \"where i live\" or \"what is my city\" of the user",
            "parameters": {"type": "object", "properties": {}}
        }
    }
]

# MAP
FUNCTION_NAMES_TO_FUNCTION_MAP = {
    "get_current_time": get_current_time,
    "get_city_weather": get_city_weather,
    "get_user_city": get_user_city,
}


def run_tool(tool_call):
    func_name = tool_call.function.name
    try:
        func_args = json.loads(tool_call.function.arguments or "{}")
        log(f"🔨 {func_name}({func_args})")
        fn = FUNCTION_NAMES_TO_FUNCTION_MAP[func_name]
        result = fn(**func_args)
        
    except Exception as e:
        result = f"Error while running {func_name}: {str(e)}"    
        
    log(f"  └➜ {result}")
    
    return result