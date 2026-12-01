from datetime import datetime

def get_current_time():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


#TOOLS = [{}, {}, {}]    --> multiple tools ka aaray aise define krte h
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "Return the current date and time as a formatted string",
            "parameters": {"type": "object", "properties": {}}
        }
    }
]

# MAP
FUNCTION_NAMES_TO_FUNCTION_MAP = {
    "get_current_time": get_current_time
}