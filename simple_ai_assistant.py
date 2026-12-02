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

#safety limit: the max number of model rounds for one use question
MAX_STEPS = 5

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
    
    #chained tool calling
    for step in range(MAX_STEPS):
        response = client.chat.completions.create(
                model=os.getenv("MODEL"),
                messages=message,
                tools=TOOLS
            )
            
        msg = response.choices[0].message
        
        if not msg.tool_calls:
            break
        
        message.append(msg)
        
        for tool_call in msg.tool_calls:
            func_name = tool_call.function.name
            func_args = {}
            
            try:
                func_args = json.loads(tool_call.function.arguments or "{}")
                fn = FUNCTION_NAMES_TO_FUNCTION_MAP[func_name]
                result = fn(**func_args)
                
            except Exception as e:
                result = f"Error while running {func_name}: {str(e)}"    
            
            message.append(
                {
                "role": "tool", 
                "tool_call_id": tool_call.id,
                "content": str(result)
                }
            )
         
    else:         # in python, else after for loop executes if the loop is not broken by break statement
        #Ran out of steps: the model never gave the final answer 
        fallback = "Sorry, I could not finish this within the step limit."
        message.append(
            {
                "role": "assistant",
                "content": fallback
            }
        )
        print("\nAssistant:" + fallback)
        continue
        
        
    message.append(
        {
            "role": "assistant", 
            "content": msg.content
        }
    )  
    
    print("\nAssistant:" + msg.content)      