from typing import List, Callable
from enum import Enum
import json
import os
from dotenv import load_dotenv
from openai import OpenAI
from tool_schema import Tool
import tools  
from duckduckgo_search import DDGS
import inspect
from typing import Dict, Any, Callable

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
class Role(Enum):
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"
    TOOL = "tool"

class Message:
    def __init__(self, role: Role, content: str):
        '''
        simple LLM message structure
        role: Role
        content: str
        '''
        self.role = role
        self.content = content

    def __str__(self):
        return f"{self.role.value}: {self.content}"
    
    def message(self) -> dict:
        return {"role": self.role.value, "content": self.content}

'''
Moved TOOL to a separate file for modularity
and to resolve circular import issues
see tool_schema.py 
'''
class Agent: 

    '''
    Our actual agent structure
    - prompts an LLM
    - parses JSON actions
    - runs tools 
    - iterates for most "accurate" answer

    '''
    def __init__(self, tools: List[Tool]):
        # TODO: Implement
        self.tools = {tool.name: tool for tool in tools}
    
    def llm_prompt(self):
        tool_lines = []
        for tool in self.tools.values():
            tool_lines.append(f"{tool.name}: {tool.description} Parameters: {json.dumps(tool.parameters)}")
        
        prompt = (
            "You are a tool-using agent. If a tool can answer, you MUST call it.\n"
            "Do not ask for clarifications more than once. If the user asked for exchange rates, "
            "first call get_current_exchange_rate, else if the user's task fits a web search more, use the call search_internet tool. "
            "If you don't need to call a tool, produce a final answer.\n\n"
            "Available tools:\n" + "\n".join(tool_lines) + "\n\n"
            "Return STRICT JSON only:\n"
            '{"action":"call_tool","tool_name":"<name>","tool_args":{...} }  OR  '
            '{"action":"final_answer","answer":"<text>"}\n'
            'If get_current_exchange_rate returns {"ok": false, ...}, use the search_internet tool to confirm.\n'
            'Always return a final friendly answer'
        )
        return prompt
    
    def run(self, messages: List[Message]) -> Message:
        '''
        main agent loop
        messages: List[Message] - chat history
        returns: Message - final assistant message
        '''
        msgs = [{
            "role": "system",
            "content": self.llm_prompt()
        }] + [msg.message() for msg in messages]

        response = client.chat.completions.create(
            model = "gpt-4o", 
            messages = msgs, 
            tools = [tool.jsonify() for tool in self.tools.values()], 
        )

        response_msg = response.choices[0].message
        # print("Response message:", response_msg)
        
        tool_calls = response_msg.tool_calls
        # print(tool_calls)
        if tool_calls:
            available_functions = {
                "get_current_exchange_rate": tools.get_current_exchange_rate,
                "search_internet": tools.search_internet
            }
            msgs.append(response_msg.model_dump())  # Append the assistant's message
            for tool_call in tool_calls:
                function_name = tool_call.function.name
                function = available_functions.get(function_name)
                function_args = json.loads(tool_call.function.arguments)
                
                # Here we retrieve the function signature and call the function with given arguments
                # we use inspect so that we have a space for default args if needed
                sig = inspect.signature(function)
                if function_name is None:
                    tool_output = json.dumps({"error": f"unknown tool: {function_name}"})
                
                call_args = {
                    k: function_args.get(k, v.default)
                    for k, v in sig.parameters.items()
                    if k in function_args or v.default is not inspect.Parameter.empty
                }

                fn_response = function(**call_args)
                tool_content = json.dumps(fn_response)

                tool_message = {
                        "tool_call_id": tool_call.id, 
                        "role": "tool",
                        "name": function_name,
                        "content": tool_content,
                    }

                msgs.append(tool_message)  
        
            prose_json = {
                "role": "system",
                "content": (
                    "You now have the tool results. Reply to the user in clear, natural language. "
                    "No JSON. No tools."
                )
            }

            answer_msgs = [prose_json] + msgs[1:]

            second_response = client.chat.completions.create(
                model="gpt-4o",
                messages=answer_msgs,
            )
            out = second_response.choices[0].message.content or ""
            return out
        else:
            out = "As of now, I'm only designed for currency lookup or web searches! Lmk if I can help with either"
            return str(out)

# agent = Agent(tools=[exchange_rate, web_search])
# prompt = "How much is a dollar worth in Britain? How about japan?"
# agent.run(messages=[Message(role=Role.USER, content=prompt)])