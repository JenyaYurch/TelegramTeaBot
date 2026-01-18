# LAB: Create a ReAct Agent

### **Lab Outline:**

In this lab, you will need to complete the following tasks;

- **Task 1 :** Define the agent brain
- **Task 2 :** Define the agent tools
- **Task 3 :** Define an agent logic
- **Task 4 :** Create the agent
- **Task 5 :** Run the agent

### **Task 1: Define the Brain of the Agent**

```python
from langchain.agents import AgentType, initialize_agent
from langchain_databricks import ChatDatabricks

## define the brain
llm_llama = ChatDatabricks(endpoint="databricks-meta-llama-3-3-70b-instruct", max_tokens = 2500)
```

```python
## let's test the brain
llm_llama.invoke("Hi! How are you?")
```

### **Task 2 : Define Tools that the Agent Will Use**

**Wikipedia Tool:**

```python
from langchain.tools import WikipediaQueryRun
from langchain_community.utilities import WikipediaAPIWrapper

api_wrapper = WikipediaAPIWrapper(top_k_results=3, doc_content_chars_max=1000)
tool_wiki = WikipediaQueryRun(api_wrapper=api_wrapper)
```

```python
## Test the Wikipedia tool
tool_wiki.run("Biluochun")
```

**DuckDuckGo Search Tool:**

```python
## DuckDuckGo Search Tool
from langchain_community.tools.ddg_search import DuckDuckGoSearchRun

tool_news = DuckDuckGoSearchRun()
```

```python
## Test DuckDuckGo tool
tool_news.run("Biluochun tea prices")
```

**YouTube Search Tool:**

```python
from langchain_community.tools import YouTubeSearchTool

tool_youtube = YouTubeSearchTool()
```

```python
## Test the YouTube search tool 
tool_youtube.run("Biluochun tea history")
```

**Define Toolset:**

```python
tools = [tool_wiki, tool_youtube, tool_news]
```

### **Task 3: Define Agent Logic**

An agent requires a planning prompt that defines how it should **reason and act**. LangChain provides a few ready-to-use prompt templates through its [**LangChain Hub**](https://smith.langchain.com/hub), including those that follow the **ReAct (Reason + Act)** style.

In this task, you'll pull a pre-defined ReAct-style prompt from LangChain Hub, which is designed to work with tool-using agents.

> 💡 Using the Hub simplifies your code and ensures you're working with prompt templates that are community-tested and regularly maintained.
> 

📚 [Learn more: LangChain Agent Executor Documentation](https://python.langchain.com/docs/how_to/agent_executor/#create-the-agent)

```python
## Import LangChain Hub
from langchain import hub
## Pull a ReAct-style prompt for function/tool-calling agents
prompt = hub.pull("hwchase17/openai-functions-agent")
## Display the prompt structure
prompt.messages
```

### **Task 4: Create the Agent**

```python
from langchain.agents import AgentExecutor, create_tool_calling_agent

agent = create_tool_calling_agent(llm_llama, tools, prompt)
agent_exec  = AgentExecutor(agent=agent, tools=tools, verbose=True, handle_parsing_errors=True)
```

### **Task 5: Run the Agent**

**Use this prompt:**

> What do you think about investing in Apple stock? Provide an overview of the latest news about the company. Next, search a video on YouTube which reviews Apple's latest financials.
> 
> 
> Format the final answer as HTML.
> 

```python
response = agent_exec.invoke({"input": 
    """
    What do you think about Biluochun tea? Provide an overview the tea. Next, search a video on YouTube which reviews Biluochun tea.

    Format the final answer as HTML.
    """})

displayHTML(response["output"])
```