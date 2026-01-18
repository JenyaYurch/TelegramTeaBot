# The application planning process

[Tea Suggester Telegram Bot — Requirements (SDLC).md](The%20application%20planning%20process/Tea%20Suggester%20Telegram%20Bot%20%E2%80%94%20Requirements%20(SDLC)%20m%20754fe8951d72474bb47f6664697e97ab.md)

![image.png](The%20application%20planning%20process/image.png)

### Pipeline Assembly

- **Set up Retriever**: Connect to a Databricks Vector Search index.
- **Configure LLM**: Choose your foundation model (e.g., DBRX) via an API.
- **Develop Prompt**: Craft instructions and guardrails for the model.
- **Create Chain**: Use LangChain to link retriever, prompt, and LLM.

## **AI System Details**

**New Order suggestion:** Let's consider **a compound AI system designed to handle customer requirements(and previous orders) and suggest teas from a database/warehouse**. The customer contacts the sales department via a chat interface, describes their preferences, and sets up a new order based on their tea preferences and requirements.

- **Example Agent-User Interaction:**
    
    **👱‍♀️ Customer**: "I'm happy with the quality and taste of my last teas I received. I want to place a new order. Please suggest 3 teas identical to my last order and 5 new teas. They should be green, spring harvest from this year, with fruit flavor."
    
    **🤖 AI Agent:** "I'm happy to hear that you satisfied with your purchase. Let me look into this for you."
    
    **🤖 AI Agent:** (after processing): "We can offer you [list of teas  identical to last order] and  [list of teas with fruit flavor]. Which would you prefer?"
    
    **👱‍♀️ Customer:** "Great, thanks. I would like a place an order on [final list of teas from suggested **AI Agent teas + tea, which Customer added manualy**] please."
    
    **🤖 AI Agent:** "I've arranged for a placement to be sent to you immediately. We are happy to work with you and thank you for your order."
    
- The List of all necessary components for Tea Order Suggestion AI System
    
    **Chat Interface Component:** Captures customer preferences and order requests via a chat platform and displays AI responses.
    
    **Natural Language Processing (NLP) Component:** Interprets customer input to understand tea preferences, requirements, and order context.
    
    **Data Retrieval Component:** Retrieves customer’s previous order history and tea inventory data from the company’s database.
    
    **Preference Analysis Component:** Analyzes customer preferences and past orders to identify matching tea profiles (e.g., green, spring harvest, fruit-flavored).
    
    **Recommendation Engine Component:** Suggests teas based on customer preferences, past orders, and available inventory.
    
    **Inventory Management Component:** Checks tea availability and stock levels in the warehouse to ensure feasible recommendations.
    
    **Response Generation Component:** Crafts clear and personalized responses with tea suggestions for the customer.
    
    **Order Processing Component:** Automates the creation and confirmation of new orders based on customer selections.
    
    **Feedback Logging Component:** Records customer preferences, order details, and interactions for future personalization.
    
    **Notification Component:** Sends order confirmations and updates to customers via email, SMS, or chat.
    
    **Analytics and Reporting Component:** Tracks order trends and customer preferences to optimize tea recommendations and inventory management.
    
- **Libraries or Frameworks for Each Component**
    
    
    | **Component** | **Suggested Tools / Libraries** |
    | --- | --- |
    | Customer Chat UI | React, Streamlit, Twilio |
    | NLU | Hugging Face Transformers, spaCy, OpenAI |
    | Issue Classifier | Scikit-learn, MLflow, FastAPI |
    | Customer Profile Retrieval | SQLAlchemy, Databricks SQL |
    | Customer Database | Delta Lake, PostgreSQL |
    | Product Quality Insights | LangChain, PySpark, Sentence Transformers |
    | Decision Engine | LangChain Agents, rule-based engine, MLflow |
    | LLM Response Generator | OpenAI GPT-4, Claude, Mosaic AI |
    | Action Executor | Airflow, REST APIs, Azure Functions |
    | Order System / CRM | Salesforce APIs, Webhooks |
    | Audit & Logging Module | MLflow Logging, Datadog, Delta Logs |

<aside>

**Read and think more about Haystack!**

Haystack is an open-source Python framework for building custom applications with LLMs, focusing on document retrieval, text generation, and summarization.

</aside>

---

https://docs.databricks.com/aws/en/machine-learning/model-serving/score-foundation-models#query-a-chat-completion-model

First, set up credentials for authentication:

```python
export DATABRICKS_HOST=...
export DATABRICKS_TOKEN=...
```

See [https://docs.databricks.com/en/dev-tools/auth.html](https://docs.databricks.com/en/dev-tools/auth.html) for other authentication methods.

## Design A Compound AI System

![](The%20application%20planning%20process/55f99891-d2d8-4ba0-8106-d2b2a650c082.png)

1. `Run_search`: Retrieve relevant data
2. `Run_summary`: Synthesize the retrieved data into concise overviews
3. `Run_get_context`: Contextualize information for specific queries
4. `Run_qa`: Facilitate question-answering based on the provided context

```python
import mlflow
      import mlflow.pyfunc
      class CompoundRAGModel(mlflow.pyfunc.PythonModel):
          def predict(self, context, model_input: dict) -> str:
              """
              Runs a multi-stage reasoning system to generate a response.
              - model_input (dict): Expects key 'query' containing the query string.
              """
              query = model_input.get("query", "")
              if not query:
                  raise ValueError("Query is required for prediction.")
              # Step 1: Retrieve search results
              search_result: SimilaritySearchResult = self.run_search(query)
              # Step 2: Generate context
              context: str = self.generate_context(search_result)
              # Step 3: Get final response
              qa_result: QaModelResult = self.run_qa(query, context)
              return qa_result.get_answer()
      # Registering the model in MLflow
      with mlflow.start_run():
          mlflow.pyfunc.log_model("compound_rag_model", python_model=CompoundRAGModel())
```

## Evaluation

![image.png](The%20application%20planning%20process/image%201.png)