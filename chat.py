# Example Usage
from agent import Agent, Message, Role
import tools
from typing import List, Callable
import requests

tool_kit = tools.TOOL_SPECS
agent = Agent(tools=tool_kit)

def chat():
    print("Type \'exit\' to quit chat.")
    messages = []
    while True:
        user_input = input("You: ")
        if user_input.strip().lower() == "exit":
            print("Goodbye!")
            break
        if user_input == "":
            continue
        messages.append(Message(role=Role.USER, content=user_input))
        response = agent.run(messages=messages)
        if response is None:
            response = Message(
                role=Role.ASSISTANT,
                content="I couldn't process your request."
            )
        messages.append(Message(role=Role.ASSISTANT, content=response))
        print(f"AI: {response}\n")
        # print(messages)
    
if __name__ == "__main__":
    chat()
