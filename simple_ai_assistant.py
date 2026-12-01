from openai import OpenAI
from dotenv import load_dotenv
from tools import TOOLS, FUNCTION_NAMES_TO_FUNCTION_MAP
import os
import json

load_dotenv()  #by default looks for .env file 

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

message = []
message.append(
    {
        "role": "system", 
        "content": "Act like a very humble agent and always respond in 20 words or less."
        }
    )


while True:
    user_input = input("\nAnil: ")
    if user_input.lower() in ["exit", "quit", "bye", "goodbye", "stop"]:
        break
    
    message.append({"role": "user", "content": user_input})    
    
    response = client.chat.completions.create(
        model=os.getenv("MODEL"),
        messages=message,
        tools=TOOLS
    )
    
    msg = response.choices[0].message
    if msg.tool_calls:
        message.append(msg)   # message ka history maintan krke rakhna h  
        
        for tool_call in msg.tool_calls:
            func_name = tool_call.function.name
            func_args = json.loads(tool_call.function.arguments or "{}")
            
            fn = FUNCTION_NAMES_TO_FUNCTION_MAP[func_name]
            result = fn(**func_args)
            
            message.append(
                {
                "role": "tool", 
                "tool_call_id": tool_call.id,
                "content": str(result)
                }
            )
         
        #2nd call to the LLM api after tool execution
        response = client.chat.completions.create(
            model=os.getenv("MODEL"),
            messages=message
        )
        
        msg = response.choices[0].message
     
    message.append(
        {
            "role": "assistant", 
            "content": msg.content
        }
    )  
    
    print("\nAssistant:" + msg.content)      