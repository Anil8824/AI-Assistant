# standard library imports
import os

# third-party imports
from openai import OpenAI
from dotenv import load_dotenv

# local imports
from tools import TOOLS, run_tool
from Utilities.utilities import log 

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
    user_input = input("\n👤 Anil: ")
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
        
        log(f"Step {step + 1}: Model requested {len(msg.tool_calls)} tool calls.")
        
        message.append(msg)
        
        for tool_call in msg.tool_calls:
            result = run_tool(tool_call)
            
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
        print("\n🤖 Assistant:" + fallback)
        continue
        
        
    message.append(
        {
            "role": "assistant", 
            "content": msg.content
        }
    )  
    
    print("\n🤖 Assistant:" + (msg.content or ""))      