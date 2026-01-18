# LAB: Planning an AI System for Product Quality Complaints

[1.LAB - Planning an AI System for Product Quality Complaints.ipynb](LAB%20Planning%20an%20AI%20System%20for%20Product%20Quality%20Comp/1.LAB_-_Planning_an_AI_System_for_Product_Quality_Complaints.ipynb)

![image.png](LAB%20Planning%20an%20AI%20System%20for%20Product%20Quality%20Comp/image.png)

## **1. `run_search` Stage Attributes**

Our initial stage is run_search. Our intent is to get a list of candidate content that will be useful to augment our qa_model. Check out [Query a Vector Search Endpoint](https://docs.databricks.com/en/generative-ai/create-query-vector-search.html#query-a-vector-search-endpoint) to see examples using Databricks Vector Search.

### Get an index.

```python
get_index(endpoint_name=None, index_name=None)
```

**Parameters:**

- **endpoint_name** (*Option[str]*) – The optional name of the endpoint.
- **index_name** (*str*) – The name of the index.

### Similarity search on the index.

This returns the top K results that are most similar to the query.

```python
similarity_search(columns, query_text=None, query_vector=None, filters=None, num_results=5, debug_level=1, query_type=None)
```

**Parameters:**

- **columns** – List of column names to return in the results.
- **query_text** – Query text to search for. *We'll want to provide the question being asked to search against.*
- **query_vector** – Query vector to search for.
- **filters** – Filters to apply to the query.
- **num_results** – Number of results to return.
- **debug_level** – Debug level to use for the query.
- **score_threshold** – Score threshold to use for the query.
- **query_type** – The type of this query. Supported values are "ANN" and "HYBRID".

## 2. **`run_summary` Stage Attributes**

We'll look at the run_summary method before we look at what needs to be done to run it asynchronously with run_augment. Recall that the output of our previous stage will be a dataclass, but ultimately that dataclass will need to be transformed into it's essential parts as a list of `tuple(id, content)`. Each iteration of run_summary will therefore have content and id variables in context from a single search result.

### `get_deploy_client`

*We'll want to have the deploy_client set during instantiation. Since we know the deploy client will be Databricks, we can instantiate with a static argument, **get_deploy_client("databricks")** To keep the model_endpoint consistant across call, we'll make the model_endpoint used for summary provided as an application argument. Thus, the **predict** method will have one argument populated from an application argument:* **endpoint_name**: str

**example:**

```
from mlflow.deploymentsimport get_deploy_client

client= get_deploy_client("databricks")
endpoints= client.list_endpoints()
assert endpoints== [
    {
        "name": "chat",
        "creator": "alice@company.com",
        "creation_timestamp": 0,
        "last_updated_timestamp": 0,
        "state": {...},
        "config": {...},
        "tags": [...],
        "id": "88fd3f75a0d24b0380ddc40484d7a31b",
    },
]
```

## **3. (Optional) `run_augment` Stage Attributes**

Now let's plan what's necessary to execute `run_summary` asynchronously. The actual lesson of how asyncio works is beyond the scope of this instruction. However, we can still go through the planning exercise for a stage that runs asynchronously. If you are uncomfortable that you are planning without understanding exactly how every library works, take comfort in the fact that a lot of library discovery takes place during planning.

Use [asyncio](https://docs.python.org/3/library/asyncio.html) to execute run_summary coroutines asynchronously. You will need to have an event loop, make the run_summary method execute as a coroutine, and gather the results.

```python
asyncio.get_event_loop
asyncio.to_thread
asyncio.gather
```

## **4. `run_get_context` Stage Attributes**

This stage we just need to take the results of our `run_augment` stage and convert into a context for our QA stage. That's right, a stage doesn't have to include an LLM. While this stage could have been made part of the stage before or after, it's broken out as it's own entity so this compound app could have a non-LLM stage.

## **5. `run_qa` Stage Attributes**

We'll look at the `run_qa` stage. To make things interesting we are going to use a Chat LLM type instead of a Completion LLM type like we used in run_summary. That means you should take a look at [Chat Model](https://docs.databricks.com/en/machine-learning/model-serving/score-foundation-models.html#query-a-chat-completion-model) Docs. It may look the same as the completion model signature, but look closely, it's not.

*We'll want to have the deploy_client set during instantiation. Since we know the deploy client will be Databricks, we can instantiate with a static argument, **get_deploy_client("databricks")** To keep the model_endpoint consistant across calls, we'll make the model_endpoint used for QA provided as an application argument. Thus, the **predict** method will have one argument populated from an application argument:* **endpoint_name**: str

From [Chat Model Docs](https://docs.databricks.com/en/machine-learning/model-serving/score-foundation-models.html#query-a-chat-completion-model) we see that we need to provide messages. The messages format is a list of dict to handle message history, but we'll just need to coerse a prompt into this format. Our prompt will take the following: **context**: str; **question**: str

Our output from predict will be a response dict. From that, we'll put that in a dataclass for ease of use:

```python
@dataclass
class SummaryModelResult:
  id: int
  object: str
  model: str
  choices: [dict] = ...
  usage: dict = ...
```

## **6. (Optional) `main` Putting the Stages Together**

Time to take all that work planning each individual stage and putting it all together. Take a look below how our individual state planning greatly simplifies chaining our stages together. Not only is it succinct and easy to read, the logical separation and inclusion of dataclasses will also make the following future developer tasks much more straight forward:

- **Testing**: Test can be written by each module we've created making it easier than would have otherwise been if we wrote our code as a script.
- **Tracing**: Beyond the scope of this instruction, but adding trace decorators each stage will allow better evaluation for future improvements.
- **Parameterizing**: By extraction out what all parameters are in the solution, we now have an understanding of our parameter space and ability to create new model versions by simply modifying parameters with no code updates.

**example:**

```python
def main(self, question: str) -> str:
          search_result: SimilaritySearchResult = self.run_search(question)
          augmented_result: Tuple[SearchResultAugmentedContent, ...] = self.run_augment(search_result, question)
          context: str = self.run_get_context(augmented_result)
          qa_result: QaModelResult = self.run_qa(question, context)
          returnqa_result.get_answer()
```

## **7. (Optional) Compound App as Pyfunc Model**

Our main method is nice, it can take a string and return a string. However, while local execution is nice, we'd really like our model to be deployable and be evaluated just as if it were a foundation model or external model. MLFlow and Databricks accomplish model deployments through built-in model types. Since we are not using a model library, we can use MLFlow's general form of a `pyfunc` model, and we can use a specific subclass of `mlflow.PythonModel`.

**example:**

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

**`mlflow.pyfunc.log_model()` -  is used for model deployment.**

**`model_input: dict** (expects key "query")` **- Signature-Input**