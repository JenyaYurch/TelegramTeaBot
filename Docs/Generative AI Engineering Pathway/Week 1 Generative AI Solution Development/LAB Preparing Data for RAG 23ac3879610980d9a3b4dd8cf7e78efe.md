# LAB: Preparing Data for RAG

**In this demo, we will focus on ingesting PDF documents as a source for our retrieval process.** First, we will ingest the PDF files and process them using self-managed vector search embeddings.

**Learning Objectives:**

*By the end of this demo, you will be able to:*

- Split the data into chunks that are at least as small as the maximum context window of the LLM to be used later.
- Describe how to appropriately choose an embedding model.
- Compute embeddings for each of the chunks using a Databricks-managed embedding model.
- Use the chunking strategy to divide up the context information to be provided to a model.

## Classroom Setup

Install required libraries.

```python
%pip install -q -U llama-index PyPDF2
dbutils.library.restartPython()
```

**Other Conventions:**

Throughout this demo, we'll refer to the object `DA`. This object, provided by Databricks Academy, contains variables such as your username, catalog name, schema name, working directory, and dataset locations. Run the code block below to view these details:

```python
print(f"Username:          {DA.username}")
print(f"Catalog Name:      {DA.catalog_name}")
print(f"Schema Name:       {DA.schema_name}")
print(f"Working Directory: {DA.paths.working_dir}")
print(f"Dataset Location:  {DA.paths.datasets}")
```

- **f"..."**: F-string notation in Python that allows embedding expressions inside string literals using curly braces.
- **DA**: An object provided by Databricks Academy containing user and environment variables.
- **username**: Property of the DA object that stores the current user's username.
- **catalog_name**: Property storing the name of the catalog being used in the Databricks environment.
- **schema_name**: Property containing the database schema name being used.
- **paths**: Object containing various file path information.
- **working_dir**: Property of the paths object containing the current working directory path.
- **datasets**: Property of the paths object containing the location of available datasets.

## **Demo Overview**

For this example, we will add research articles on GenerativeAI as PDFs from [Arxiv resources page](https://arxiv.org/abs/2309.07930) to our knowledge database.

![image.png](LAB%20Preparing%20Data%20for%20RAG/image.png)

Here are all the detailed steps:

- Use Spark to load the binary PDFs into our first table.
- Use the `unstructured` library to parse the text content of the PDFs.
- Use `llama_index` or `langchain` to split the texts into chunks.
- Compute embeddings for the chunks.
- Save our text chunks + embeddings in a Delta Lake table, ready for Vector Search indexing.

Databricks Lakehouse AI not only provides state of the art solutions to accelerate your AI and LLM projects but also to accelerate data ingestion and preparation at scale, including unstructured data like PDFs.

## **Extract PDF Content as Text Chunks**

As the first step, we need to ingest PDF files and divide the content into chunks. PDF files are already downloaded during the course step and stored in **datasets path**.

```python
# Reduce the arrow batch size as our PDF can be big in memory
spark.conf.set("spark.sql.execution.arrow.maxRecordsPerBatch", 10)
# spark - Apache Spark distributed computing framework
# conf - configuration object for Spark settings
# set - method to update a configuration parameter
# spark.sql.execution.arrow - Apache Arrow integration with Spark SQL
# maxRecordsPerBatch - parameter controlling how many records are processed in a single batch
```

```python
# Define the path to the ArXiv articles and the name for the table we'll create
articles_path = f"{DA.paths.datasets.arxiv}/arxiv-articles/"
table_name = f"{DA.catalog_name}.{DA.schema_name}.pdf_raw_text"

# Read PDF files using Spark's binaryfile format
# - format("binaryfile"): Treats files as binary data instead of text
# - option("recursiveFileLookup", "true"): Searches subdirectories for files
# - load(articles_path): Loads all files from the specified path
df = (
        spark.read.format("binaryfile")
        .option("recursiveFileLookup", "true")
        .load(articles_path)
        )

# Save the dataframe as a table in the Databricks catalog
# - mode("overwrite"): Replaces the table if it already exists
# - saveAsTable(table_name): Creates a managed table with the specified name
df.write.mode("overwrite").saveAsTable(table_name)

# Display the dataframe contents in the notebook
display(df)
```

Let's view the content of one of the articles.

```python
# The parse_bytes_pypdf function was created during our classroom setup using the PyPDF2 library. This function extracts text from a PDF file given its binary content.

with open(f"{articles_path}2302.06476.pdf", mode="rb") as pdf:
  doc = parse_bytes_pypdf(pdf.read()) 
  print(doc)
```

- **open()** - Function used to open a file for reading or writing operations.
- **f"{articles_path}2302.06476.pdf"** - String formatting to create the full file path to the PDF document.
- **mode="rb"** - Parameter specifying the file should be opened in binary read mode (needed for PDF files).
- **as pdf** - Context manager assignment that stores the file object as the variable 'pdf'.
- **pdf.read()** - Method that reads the entire binary content of the PDF file into memory.
- **parse_bytes_pypdf()** - Custom function that uses PyPDF2 to extract text content from the binary PDF data.

This looks great. We'll now wrap it with a `text_splitter` to avoid having too big pages and create a **Pandas UDF function** to easily scale that across multiple nodes.

**📌Note:** The pdf text isn't clean. To make it nicer, we could use a few extra LLM-based pre-processing steps, asking to remove irrelevant content like the list of chapters and to only keep the core text.

```python
import io                                       # Import module for handling binary I/O operations
import os                                       # Import module for interacting with the operating system
import pandas as pd                             # Import pandas library for data manipulation

from llama_index.core.node_parser import SentenceSplitter      # Import splitter to break text into semantic units
from llama_index.core.schema import Document                   # Import Document class for text representation
from llama_index.core.utils import set_global_tokenizer        # Import utility to set tokenizer globally
from transformers import AutoTokenizer                         # Import Hugging Face tokenizer
from typing import Iterator                                    # Import type hint for iteration
from pyspark.sql.functions import col, udf, length, pandas_udf, explode  # Import Spark SQL functions
from PyPDF2 import PdfReader                                   # Import PDF parsing library

# Define a function to split the text content into chunks
@pandas_udf("array&lt;string&gt;")                          # Decorator defining return type as array of strings
def read_as_chunk(batch_iter: Iterator[pd.Series]) -> Iterator[pd.Series]:  # Function processes batches of PDF content
    # Set llama2 as tokenizer
    set_global_tokenizer(                                      # Configure the tokenizer used for text splitting
      AutoTokenizer.from_pretrained("hf-internal-testing/llama-tokenizer")  # Load pre-trained LLaMA tokenizer
    )
    # Sentence splitter from llama_index to split on sentences
    splitter = SentenceSplitter(chunk_size=500, chunk_overlap=50)  # Initialize splitter with chunk size and overlap
    
    def extract_and_split(b):                                  # Inner function to process each PDF binary
        txt = parse_bytes_pypdf(b)                             # Extract text from PDF binary data
        if txt is None:                                        # Handle case where text extraction fails
            return []
        nodes = splitter.get_nodes_from_documents([Document(text=txt)])  # Split text into manageable chunks
        return [n.text for n in nodes]                         # Return list of text chunks

    for x in batch_iter:                                       # Process each batch of PDF data
        yield x.apply(extract_and_split)                       # Apply extraction function to each item in batch
```

```python
df_chunks = (df
                .withColumn("content", explode(read_as_chunk("content")))
                .selectExpr('path as pdf_name', 'content')
                )
display(df_chunks)
```

- **df_chunks** - Variable that will store the resulting DataFrame after transformations
- **(df** - Starting with the original DataFrame containing PDF binary data
- **.withColumn("content", explode(read_as_chunk("content")))** - Creates a new column named "content" by applying the read_as_chunk UDF to the "content" column and then exploding the resulting array (creating one row for each chunk)
- **explode()** - Spark function that converts an array column into multiple rows, with one element per row
- **read_as_chunk()** - Custom pandas UDF defined earlier that extracts and chunks text from PDF binary data
- **.selectExpr('path as pdf_name', 'content')** - Selects and renames columns in the final DataFrame, renaming 'path' to 'pdf_name' and keeping 'content'
- **display(df_chunks)** - Displays the resulting DataFrame in the notebook output

<aside>

**💡 Chunking Overlap**: Review the content chunks and pay attention to the sentence overlap between chunks. This was defined with `SentenceSplitter` above.

</aside>

## **Embeddings with Foundation Model Endpoints**

![image.png](LAB%20Preparing%20Data%20for%20RAG/image%201.png)

Foundation Models are provided by Databricks, and can be used out-of-the-box.

Databricks supports several endpoint types to compute embeddings or evaluate a model:

- A **foundation model endpoint**, provided by databricks (ex: llama3.3-70B, databricks-claude-3-7-sonnet...)
- An **external endpoint**, acting as a gateway to an external model (ex: Azure OpenAI)
- A **custom**, fine-tuned model hosted on Databricks model service

Open the [Model Serving Endpoint page](https://dbc-55bd5f16-2e94.cloud.databricks.com/ml/endpoints) to explore and try the foundation models.

For this demo, we will use the foundation model `GTE` (embeddings) and `llama3.3-70B` (chat).

<aside>

**General text embeddings (GTE)** can map any text to a low-dimensional dense vector which can be used for tasks like retrieval, classification, clustering, or semantic search. And it also can be used in vector databases for LLMs.

</aside>

![image.png](LAB%20Preparing%20Data%20for%20RAG/image%202.png)

### **How to Use Foundation Model API**

Before computing the embeddings for the chunked text we created before, let's quickly go over how to use Foundation Model API.

**🚨 Important:** You will need Foundation Model API access for this section and the rest of the demo.

```python
from mlflow.deployments import get_deploy_client           # Import the client to interact with model deployment endpoints

# gte-large-en Foundation models are available using the /serving-endpoints/databricks-gte-large-en/invocations api. 
deploy_client = get_deploy_client("databricks")           # Initialize the deployment client for Databricks

# NOTE: if you change your embedding model here, make sure you change it in the query step too
embeddings = deploy_client.predict(                       # Call the model endpoint to generate embeddings
    endpoint="databricks-gte-large-en",                   # Specify which embedding model to use
    inputs={"input": ["What is Apache Spark?"]}           # Provide the text to be embedded as input
)
pprint(embeddings)                                        # Pretty print the resulting embeddings for inspection
```

### **Compute Chunking Embeddings**

The last step is to now compute an embedding for all our documentation chunks. Let's create an udf to compute the embeddings using the foundation model endpoint.

**📌 Note:** This part would typically be setup as a production-grade job, running as soon as a new documentation page is updated. This could be setup as a Delta Live Table pipeline to incrementally consume updates.

```python
@pandas_udf("array&lt;float&gt;")                                  # Define UDF that returns array of floats
def get_embedding(contents: pd.Series) -> pd.Series:           # Function takes pandas Series of text and returns embeddings
    import mlflow.deployments                                  # Import MLflow deployment module for model serving
    deploy_client = mlflow.deployments.get_deploy_client("databricks")  # Initialize client to connect to Databricks endpoints
    def get_embeddings(batch):                                 # Inner function to process batches of text
        # NOTE: this will fail if an exception is thrown during embedding creation (add try/except if needed) 
        response = deploy_client.predict(endpoint="databricks-gte-large-en", inputs={"input": batch})  # Call embedding model
        return [e["embedding"] for e in response.data]         # Extract embedding vectors from response

    # splitting the contents into batches of 150 items each, since the embedding model takes at most 150 inputs per request.
    max_batch_size = 150                                       # Set maximum batch size supported by the model
    batches = [contents.iloc[i:i + max_batch_size] for i in range(0, len(contents), max_batch_size)]  # Split into batches

    # process each batch and collect the results
    all_embeddings = []                                        # Initialize list to store all embeddings
    for batch in batches:                                      # Iterate through each batch of text
        all_embeddings += get_embeddings(batch.tolist())       # Process batch and add results to collection

    return pd.Series(all_embeddings)                           # Return embeddings as pandas Series
```

```python
import pyspark.sql.functions as F

df_chunk_emd = (df_chunks
                .withColumn("embedding", get_embedding("content"))
                .selectExpr("pdf_name", "content", "embedding")
                )
display(df_chunk_emd)
```

## **Save Embeddings to a Delta Table**

Now that the embeddings are ready, let's create a Delta table and store the embeddings in this table.

```sql
%sql
CREATE TABLE IF NOT EXISTS pdf_text_embeddings (
  id BIGINT GENERATED BY DEFAULT AS IDENTITY,
  pdf_name STRING,
  content STRING,
  embedding ARRAY <FLOAT>
  -- NOTE: the table has to be CDC because VectorSearch is using DLT that is requiring CDC state
  ) TBLPROPERTIES (delta.enableChangeDataFeed = true);
```

```python
embedding_table_name = f"{DA.catalog_name}.{DA.schema_name}.pdf_text_embeddings"
df_chunk_emd.write.mode("append").saveAsTable(embedding_table_name)
```