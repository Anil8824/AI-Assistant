# standard library imports
import os
from  types import SimpleNamespace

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

messages = []

#safety limit: the max number of model rounds for one use question
MAX_STEPS = 5

messages.append(
    {
        "role": "system", 
        "content": "Act like a very humble tutor and answer the user questions in a very simple way. If you don't know the answer, say 'I don't know' or 'I am not sure'. and provide answer in minimum 100 words atleast"
    }
)

def stream_chat(history):
    stream = client.chat.completions.create(
        model=os.getenv("MODEL"),
        messages=history,
        tools=TOOLS,
        stream=True
    )
    
    full_response = ""
    calls = {}
    label_printed = False  # Flag to track if the label has been printed
    
    # streaming started
    try:
        for chunk in stream:
            if not chunk.choices:
                continue
            
            delta = chunk.choices[0].delta
            
            # 1. Content streaming: do we have message ( content ) from the LLM ?
            if delta.content:
                if not label_printed:
                    print("\n🤖 Assistant: ", end="", flush=True)
                    label_printed = True  # Set the flag to True after printing the label
                print(delta.content, end="", flush=True)
                full_response += delta.content
            
            #2. tool calls
            for tc in (delta.tool_calls or []):
                obj = calls.setdefault(
                    tc.index,
                    SimpleNamespace(id=None, function=SimpleNamespace(name="", arguments="")),
                )
                if tc.id:
                    obj.id = tc.id
                if tc.function and tc.function.name:
                    obj.function.name += tc.function.name
                if tc.function and tc.function.arguments:
                    obj.function.arguments += tc.function.arguments   
            
    except KeyboardInterrupt:
        print(f"\n stopped by you ")
        calls = {}  # Clear the calls dictionary if interrupted

    if label_printed:
        print()  # Print a newline after the content streaming is done 
    
    calls_list = []
    for key in sorted(calls):
        calls_list.append(calls[key])
            
    return full_response,calls_list                
            
def build_tool_calls_payload(tool_calls):
    """
    Converts our collected tool calls into the dict format
    that the API expects inside an assistant message.
    """
    payload = []
    for tool_call in tool_calls:
        tool_call_dict = {
            "id": tool_call.id,
            "type": "function",
            "function": {
                "name": tool_call.function.name,
                "arguments": tool_call.function.arguments
            },
        }
        payload.append(tool_call_dict)

    return payload

# chat loop starts here
while True:
    
    user_input = input("\n👤 Anil: ")
    
    if user_input.lower() in ["exit", "quit", "bye", "goodbye", "stop"]:
        break
    
    messages.append(
        {
            "role": "user", 
            "content": user_input
        }
    )    
    
    #chained tool calling
    for step in range(MAX_STEPS):
        full_response, tool_calls = stream_chat(messages)
            
        #msg = response.choices[0].message
        
        if not tool_calls:
            break
        
        log(f"Step {step + 1}: Model requested {len(tool_calls)} tool calls.")
        
        messages.append(
            {
                "role": "assistant", 
                "content": full_response,
                "tool_calls": build_tool_calls_payload(tool_calls)
            }
        )
        
        for tool_call in tool_calls:
            result = run_tool(tool_call)
            messages.append(
                {
                "role": "tool", 
                "tool_call_id": tool_call.id,
                "content": str(result)
                }
            )
         
    else:         # in python, else after for loop executes if the loop is not broken by break statement
        #Ran out of steps: the model never gave the final answer 
        fallback = "Sorry, I could not finish this within the step limit."
        messages.append(
            {
                "role": "assistant",
                "content": fallback
            }
        )
        print("\n🤖 Assistant:" + fallback)
        continue
        
        
    
    
        