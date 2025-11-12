## END-USER README:

# OVERVIEW
This was fun. Haven't built a library in a while so was a bit rusty, but overall enjoyed
Some notes:

I decided to build a library with two basic functionalities: grabbing currency data and doing web searches using an exchange rate api and the duckduckgo api, respectively. 

Some queries I tried:
- "What's a dollar worth in Canada right now? Speaking of, what's the news like in Canada"
- "What's a euro worth in India?"

# How I Built It

- For me, the biggest amount of time I spent was with understanding how a tool calling library works, and what are some APIs I could use easily (no auth, payment, or key)
- This led me to shuffle between a couple APIs (initially started using FatSecret)
- To challenge myself, I decided to use an additional tool using the DuckDuckGo API, although I know external ones aren't allowed, I did it for my own learning, and know that it won't be considered in the final
- From the tool calling side, I didn't make any changes to Role class besides adding tool, 
- The Tool class itself was also straight-forward; just a jsonify method for return purposes
- The Agent class was the most challenging, as this tested my understanding of tool-calling. I used the following online resources to teach me about it:
 [https://stackoverflow.com/questions/77102881/openai-api-what-would-be-a-good-strategy-to-handle-80-function-calling]

 [https://www.ibm.com/think/topics/tool-calling]

 [https://docs.nvidia.com/aiqtoolkit/1.1.0/workflows/about/tool-calling-agent.html]

- Referring to OpenAI docs was also helpful, as it helped me understand how it uses its own native tool calling
- I found my agent.py getting large, so I decided to break down my tools into another file
- However, when I received continuous circular import error, I slightly struggled to remodularize my code quickly, but ultimately got past it
- From a design sense, I implemented as much error-handling and edge-case handling as health, from user inputs, to hallucinating arguments, to edge cases.
- The `tool` class is no longer in agent.py, as you'll see in my comments, lots of circular imports, so I moved to `tool_schema.py`
- I jotted down some notes + thought processes, including some obstacles I faced. 
- If I was allowed to use pydantic, I would probably set up a schema for an automated mass communications campaign 





Some notes I'll keep on the side while I make this. My personal journal:

1. I need more knowledge on how tool calling works within LLMs, time for some prelim. research

Both claude and openai api pages are down? No worries, will pull an older key from prev projects. 

- Getting the basic shell dished out; some ideas for more involved tools:
- recipe advisor:
    - finds a recipe online with measurements
    - finds the macronutrient information of this recipe
    - finds wine/whiskey pairings
    - nvm I can't use apis

Note: external dependencies didn't work; got this  & "C:\msys64\mingw64\bin\python3.11.exe" -m pip install --upgrade openai

This circular import error has been messing me up for 30 min. Let me just modularize
