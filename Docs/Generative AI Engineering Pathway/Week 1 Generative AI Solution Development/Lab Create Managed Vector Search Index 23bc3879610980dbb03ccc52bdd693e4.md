# Lab: Create Managed Vector Search Index

# **Create Self-managed Vector Search Index**

In the previous demo, we chunked the raw PDF document pages into small sections, computed the embeddings, and saved it as a Delta Lake table. Our dataset is now ready.

Next, we'll configure Databricks Vector Search to ingest data from this table.

Vector search index uses a Vector search endpoint to serve the embeddings (you can think about it as your Vector Search API endpoint).

Multiple Indexes can use the same endpoint. Let's start by creating one.

**Learning Objectives:**

*By the end of this demo, you will be able to;*

- Set up an endpoint for Vector Search.
- Store the embeddings and their metadata using the Vector Search.
- Inspect the Vector Search endpoint and index using the UI.
- Retrieve documents from the vector store using similarity search.

## **Classroom Setup**

Install required libraries.

```python
%pip install -U -qq databricks-vectorsearch databricks-sdk flashrank PyPDF2
dbutils.library.restartPython()
```

- **%pip**: A magic command in Jupyter/Databricks notebooks that allows installing Python packages directly from the notebook.
- **install**: The pip command to install packages.
- **-U**: A flag that tells pip to upgrade the packages if they're already installed.
- **-qq**: A flag for "quiet mode" that reduces the output verbosity during installation.
- **databricks-vectorsearch**: A library for working with vector search functionality in Databricks, enabling similarity search operations.
- **databricks-sdk**: The Databricks Python SDK, providing programmatic access to Databricks services and APIs.
- **flashrank**: A library likely used for ranking or re-ranking search results.
- **PyPDF2**: A Python library for reading and manipulating PDF files, used to extract text from PDFs.
- **dbutils.library.restartPython()**: A Databricks utility function that restarts the Python interpreter to ensure newly installed libraries are properly loaded.

**Other Conventions:**

Throughout this demo, we'll refer to the object `DA`. This object, provided by Databricks Academy, contains variables such as your username, catalog name, schema name, working directory, and dataset locations. Run the code block below to view these details:

```python
print(f"Username:          {DA.username}")
print(f"Catalog Name:      {DA.catalog_name}")
print(f"Schema Name:       {DA.schema_name}")
print(f"Working Directory: {DA.paths.working_dir}")
print(f"Dataset Location:  {DA.paths.datasets}")
```

## **Demo Overview**

As seen in the diagram below, in this demo we will focus on the Vector Search indexing section (highlighted in orange).

![image.png](Lab%20Create%20Managed%20Vector%20Search%20Index/image.png)

## **Create a "Self-Managed" Vector Search Index**

Setting up a Databricks Vector Search index involves a few key steps. First, you need to decide on the method of providing vector embeddings. Databricks supports three options:

- providing a source Delta table containing text data
- **providing a source Delta table that contains pre-calculated embeddings**
- using the Direct Vector API to create an index on embeddings stored in a Delta table

In this demo, we will go with the second method.

Next, we will **create a vector search endpoint**. And in the final step, we will **create a vector search index** from a Delta table.

### **Setup a Vector Search Endpoint**

The first step for creating a Vector Search index is to create a compute endpoint. This endpoint serves the vector search index. You can query and update the endpoint using the REST API or the SDK.

<aside>

**🚨IMPORTANT: Vector Search endpoints must be created before running the rest of the demo. These are already created for you in Databricks Lab environment.**

</aside>

```python
# Assign a unique vector search endpoint name for the current user
vs_endpoint_prefix = "vs_endpoint_"  # Define a standard prefix for all vector search endpoints

# Create a unique name by combining the prefix with a user-specific identifier
# This ensures each user gets their own unique endpoint
vs_endpoint_name = vs_endpoint_prefix+str(get_fixed_integer(DA.unique_name("_")))  # Generate a consistent unique identifier based on username

# Display the assigned endpoint name
print(f"Assigned Vector Search endpoint name: {vs_endpoint_name}.")  # Show the created endpoint name using f-string formatting
```

- **vs_endpoint_prefix**: A string variable that creates a consistent prefix for naming vector search endpoints.
- **get_fixed_integer()**: A function that converts a string input into a consistent integer value, ensuring the same input always produces the same output number.
- **DA.unique_name()**: A Databricks Academy utility method that provides a unique identifier based on the current user's information.
- **f-string**: A Python string formatting technique (f"...{variable}...") that embeds variables directly within strings for easier readability.
- **print()**: A basic Python function that outputs information to the notebook's console, used here to display the created endpoint name.

```python
	from databricks.vector_search.client import VectorSearchClient  # Import the client library to interact with Databricks Vector Search service
from databricks.sdk import WorkspaceClient  # Import the main client for interacting with Databricks workspace features
import databricks.sdk.service.catalog as c  # Import catalog services module for managing data objects

vsc = VectorSearchClient(disable_notice=True)  # Create a Vector Search client instance with notification messages turned off

# check the status of the endpoint
wait_for_vs_endpoint_to_be_ready(vsc, vs_endpoint_name)  # Wait until the specified vector search endpoint is fully operational
print(f"Endpoint named {vs_endpoint_name} is ready.")  # Display a confirmation message when the endpoint is ready to use
```

- **from databricks.vector_search.client import VectorSearchClient**: Imports the client class that provides methods to interact with Databricks Vector Search service.
- **from databricks.sdk import WorkspaceClient**: Imports the Databricks SDK client that allows programmatic access to Databricks workspace features.
- **import databricks.sdk.service.catalog as c**: Imports the catalog service module from the Databricks SDK, likely used for data catalog operations.
- **VectorSearchClient(disable_notice=True)**: Creates a client instance for interacting with Vector Search, with notification messages disabled.
- **wait_for_vs_endpoint_to_be_ready()**: A function that pauses execution until the specified Vector Search endpoint is fully operational and ready to use.
- **print(f"...")**: Outputs a formatted string confirming the endpoint's readiness, using f-string syntax to include the endpoint name variable.

This code is setting up the necessary clients to interact with Databricks Vector Search and checking that a specific endpoint is ready before proceeding with further operations.

### **Connect Delta Table with Vector Search Endpoint**

After creating the endpoint, we can create the **vector search index**. The vector search index is created from a Delta table and is optimized to provide real-time approximate nearest neighbor searches. The goal of the search is to identify documents that are similar to the query.

**Vector search indexes appear in and are governed by Unity Catalog.**

```python
# the table we'd like to index
source_table_fullname = f"{DA.catalog_name}.{DA.schema_name}.pdf_text_embeddings"
# This line defines the full name of the Delta table containing the document embeddings, using catalog and schema from the DA object

# where we want to store our index
vs_index_fullname = f"{DA.catalog_name}.{DA.schema_name}.pdf_text_self_managed_vs_index"
# This line defines the full name for the vector search index we're creating, using the same catalog and schema structure

# create or sync the index
if not index_exists(vsc, vs_endpoint_name, vs_index_fullname):
  # This checks if the index already exists - if not, we'll create a new one
  
  print(f"Creating index {vs_index_fullname} on endpoint {vs_endpoint_name}...")
  # Simple status message to show what's happening
  
  vsc.create_delta_sync_index(
    endpoint_name=vs_endpoint_name,      # Specifies which vector search endpoint will serve this index
    index_name=vs_index_fullname,        # The full name for the index in Unity Catalog
    source_table_name=source_table_fullname,  # The table containing our embeddings
    pipeline_type="TRIGGERED",           # Sets sync to manual mode rather than automatic
    primary_key="id",                    # Column that uniquely identifies each document
    embedding_dimension=1024,            # Size of the embedding vectors from our model
    embedding_vector_column="embedding"  # Column in the source table containing the vectors
  )
else:
  # If the index already exists, we just update it with any new data
  vsc.get_index(vs_endpoint_name, vs_index_fullname).sync()
  # This retrieves the existing index and triggers a manual sync from the source table

# let's wait for the index to be ready and all our embeddings to be created and indexed
wait_for_index_to_be_ready(vsc, vs_endpoint_name, vs_index_fullname)
# Pauses execution until the index is fully built and ready for search queries

```

- **source_table_fullname**: A variable that stores the full name (catalog.schema.table) of the Delta table containing our vector embeddings.
- **vs_index_fullname**: A variable that defines where the vector search index will be stored in Unity Catalog.
- **index_exists()**: A helper function that checks if a vector search index with the specified name already exists on the endpoint.
- **vsc.create_delta_sync_index()**: A Vector Search Client method that creates a new index from a Delta table with vector embeddings.
- **endpoint_name**: Parameter specifying which vector search endpoint will serve this index.
- **pipeline_type="TRIGGERED"**: Parameter indicating that synchronization between the source table and index must be manually initiated.
- **primary_key**: Parameter defining which column uniquely identifies each row in the source table.
- **embedding_dimension**: Parameter specifying the size of the embedding vectors (must match your model's output dimension).
- **embedding_vector_column**: Parameter indicating which column in the source table contains the vector embeddings.
- **vsc.get_index()**: A method that retrieves an existing vector search index by name.
- **sync()**: A method that manually triggers synchronization between the source Delta table and the vector search index.
- **wait_for_index_to_be_ready()**: A helper function that pauses execution until the index is fully built and ready for queries.

## **Search for Similar Content**

That's all we have to do. Databricks will automatically capture and synchronize new entries in your Delta Lake Table.

Note that depending on your dataset size and model size, index creation can take a few seconds to start and index your embeddings.

Let's give it a try and search for similar content.

<aside>

**📌 Note:** `similarity_search` also supports a filter parameter. This is useful to add a security layer to your RAG system: you can filter out some sensitive content based on who is doing the call (for example filter on a specific department based on the user preference).

</aside>

```python
import mlflow.deployments
# Imports the deployments module from MLflow library, which provides tools for deploying and interacting with machine learning models

deploy_client = mlflow.deployments.get_deploy_client("databricks")
# Creates a client that connects to Databricks model serving infrastructure to interact with deployed models

question = "How Generative AI impacts humans?"
# Defines the text query that will be converted into an embedding vector

response = deploy_client.predict(endpoint="databricks-gte-large-en", inputs={"input": [question]})
# Sends the question to a text embedding model called "databricks-gte-large-en" and gets back the response
# This model converts the text into numerical vectors that represent its semantic meaning

embeddings = [e["embedding"] for e in response.data]
# Extracts just the embedding vectors from the response using a list comprehension
# These vectors can be used for semantic search or similarity comparisons

print(embeddings)
# Displays the embedding vectors in the notebook output
```

- **import mlflow.deployments**: Imports the deployments module from MLflow, which provides functionality for deploying and interacting with ML models.
- **mlflow.deployments.get_deploy_client("databricks")**: Creates a client that connects to Databricks model serving endpoints for making predictions.
- **deploy_client.predict()**: Sends a request to a deployed model endpoint to get predictions based on the provided input data.
- **endpoint="databricks-gte-large-en"**: Specifies the name of the Databricks model serving endpoint to use, in this case a text embedding model called "gte-large-en".
- **inputs={"input": [question]}**: Formats the input data as a dictionary with the expected structure for the model endpoint.
- **response.data**: Accesses the data field of the response object returned by the predict method, which contains the model's output.
- **list comprehension [e["embedding"] for e in response.data]**: Extracts just the embedding vectors from each element in the response data.

```python
# get similar 5 documents.
results = vsc.get_index(vs_endpoint_name, vs_index_fullname).similarity_search(
  query_vector=embeddings[0],
  columns=["pdf_name", "content"],
  num_results=5)

# format result to align with reranker lib format. 
passages = []
for doc in results.get("result", {}).get("data_array", []):
    new_doc = {"file": doc[0], "text": doc[1]}
    passages.append(new_doc)

pprint(passages)
```

## **Re-ranking Search Results**

For re-ranking the results, we will use a very light library. [**`flashrank`**](https://github.com/PrithivirajDamodaran/FlashRank) is an open-source reranking library based on SoTA cross-encoders. The library supports multiple models, and in this example we will use `rank-T5` model.

After re-ranking you can review the results to check if the order of the results has changed.

<aside>

**💡Note:** Re-ranking order varies based on the model used!

</aside>

```python
from flashrank import Ranker, RerankRequest

# Ensure the model file exists at this path or update the path accordingly
cache_dir = f"{DA.paths.working_dir}/opt"

ranker = Ranker(model_name="rank-T5-flan", cache_dir=cache_dir)

rerankrequest = RerankRequest(query=question, passages=passages)
results = ranker.rerank(rerankrequest)
print(*results[:3], sep="\n\n")
```