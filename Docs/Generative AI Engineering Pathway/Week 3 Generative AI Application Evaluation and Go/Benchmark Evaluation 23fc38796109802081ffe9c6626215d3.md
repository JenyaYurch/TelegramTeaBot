# Benchmark Evaluation

## **Step 1: Setup Models to Use**

Next, we will setup the model that will be used for evaluation.

We will use **Databricks Claude 3.7 Sonnet** and **Llama 3.3 70B Instruct** for evaluation.

```python
from databricks.sdk.service.serving import ChatMessage
from databricks.sdk import WorkspaceClient

w = WorkspaceClient()

# Define the first model for summarization
def query_summary_system(input: str) -> str:
    messages = [
        {
            "role": "system",
            "content": "You are an assistant that summarizes text. Given a text input, you need to provide a one-sentence summary. You specialize in summarizing reviews of grocery products. Please keep the reviews in first-person perspective if they're originally written in first person. Do not change the sentiment. Do not create a run-on sentence – be concise."
        },
        { 
            "role": "user", 
            "content": input 
        }
    ]
    messages = [ChatMessage.from_dict(message) for message in messages]
    chat_response = w.serving_endpoints.query(
        name="databricks-claude-3-7-sonnet",
        messages=messages,
        temperature=0.1,
        max_tokens=128
    )

    return chat_response.as_dict()["choices"][0]["message"]["content"]

# Define the second model for summarization
def challenger_query_summary_system(input: str) -> str:
    messages = [
        {
            "role": "system",
            "content": "You are an assistant that summarizes text. Given a text input, you need to provide a one-sentence summary. You specialize in summarizing reviews of grocery products. Please keep the reviews in first-person perspective if they're originally written in first person. Do not change the sentiment. Do not create a run-on sentence – be concise."
        },
        { 
            "role": "user", 
            "content": input 
        }
    ]
    messages = [ChatMessage.from_dict(message) for message in messages]
    chat_response = w.serving_endpoints.query(
        name="databricks-meta-llama-3-3-70b-instruct",
        messages=messages,
        temperature=0.1,
        max_tokens=128
    )

    return chat_response.as_dict()["choices"][0]["message"]["content"]
```

Let's test the models!

```python
query_summary_system(
    "This is the best frozen pizza I've ever had! Sure, it's not the healthiest, but it tasted just like it was delivered from our favorite pizzeria down the street. The cheese browned nicely and fresh tomatoes are a nice touch, too! I would buy it again despite it's high price. If I could change one thing, I'd made it a little healthier – could we get a gluten-free crust option? My son would love that."
)

# "I found this frozen pizza to be the best I've ever had, with restaurant-quality taste and nicely browned cheese, though I wish they'd offer a healthier gluten-free option despite the high price."
```

```python
challenger_query_summary_system(
    "This is the best frozen pizza I've ever had! Sure, it's not the healthiest, but it tasted just like it was delivered from our favorite pizzeria down the street. The cheese browned nicely and fresh tomatoes are a nice touch, too! I would buy it again despite it's high price. If I could change one thing, I'd made it a little healthier – could we get a gluten-free crust option? My son would love that."
)

# "I think this is the best frozen pizza I've ever had, with a delicious taste similar to a pizzeria's, and I would buy it again despite its high price."
```

To complete this workflow, we'll focus on the following steps:

1. Obtain a benchmark set for evaluating summarization
2. Compute summarization-specific evaluation metrics using the benchmark set
3. Compare performance with another LLM using the benchmark set and evaluation metrics

## **Step 2: Benchmark and Reference Sets**

As a reminder, our task-specific evaluation metrics (including ROUGE for summarization) require a benchmark set to compute scores.

There are two types of reference/benchmark sets that we can use:

1. Large, generic benchmark sets commonly used across use cases
2. Domain-specific benchmark sets specific to your use case

For this demo, we'll focus on the former.

### **Generic Benchmark Set**

First, we'll import a generic benchmark set used for evaluating text summarization.

We'll use the data set used in [Benchmarking Large Language Models for News Summarization](https://arxiv.org/abs/2301.13848) to evaluate how well our LLM solution summarizes general text.

This data set:

- is relatively large in scale at 599 records
- is related to news articles
- contains original text and *author-written* summaries of the original text

**Question:** What is the advantage of using ground-truth summaries that are written by the original author?

```python
import pandas as pd

# Read and display the dataset
eval_data = pd.read_csv("/Volumes/dbacademy_news/v01/csv/news-summaries.csv")
display(eval_data)
```

## **Step 3: Compute the ROUGE Evaluation Metric**

Next, we will want to compute our ROUGE-N metric to understand how well our system summarizes grocery generic text using the benchmark dataset.

We can compute the ROUGE metric (among others) using MLflow's new LLM evaluation capabilities. MLflow LLM evaluation includes default collections of metrics for pre-selected tasks, e.g, “question-answering” or "text-summarization" (our case). Depending on the LLM use case that you are evaluating, these pre-defined collections can greatly simplify the process of running evaluations.

The `mlflow.evaluate` function accepts the following parameters for this use case:

- An LLM model
- Reference data for evaluation (our benchmark set)
- Column with ground truth data
- The model/task type (e.g. `"text-summarization"`)

<aside>

**Note:** The `text-summarization` type will automatically compute ROUGE-related metrics. For some metrics, additional library installs will be needed – you can see the requirements in the printed output.

</aside>

```python
# A custom function to iterate through our eval DF
def query_iteration(inputs):
    answers = []

    for index, row in inputs.iterrows():
        completion = query_summary_system(row["inputs"])
        answers.append(completion)

    return answers

# Test query_iteration function – it needs to return a list of output strings
query_iteration(eval_data.head())
```

```python
import mlflow

# MLflow's `evaluate` with a custom function
results = mlflow.evaluate(
    query_iteration,                      # iterative function from above
    eval_data.head(50),                   # limiting for speed
    targets="writer_summary",             # column with expected or "good" output
    model_type="text-summarization"       # type of model or task
)
```

We can view the results for individual records by subsetting the handy `.tables` object.

Notice all of the different versions of the ROUGE metric. These are calculated using the HuggingFace `evaluator` library, and the metrics are detailed [here](https://huggingface.co/spaces/evaluate-metric/rouge).

In summary, the descriptions of each metric are below:

- "rouge1": unigram (1-gram) based scoring
- "rouge2": bigram (2-gram) based scoring
- "rougeL": Longest common subsequence based scoring.
- "rougeLSum": splits text using "\n"

```
display(results.tables["eval_results_table"].head(10))
```

And we can view summarized (mean, variance, etc.) model-level (rather than record-level) results with the following:

```
results.metrics
```

### **What does good look like?**

The ROUGE metrics range between 0 and 1 – where 0 indicates extremely dissimilar text and 1 indicates extremely similar text. However, our interpretation of what is "good" is usually going to be use-case specific. We don't always want a ROUGE score close to 1 because it's likely not reducing the text size too much.

To explore what "good" looks like, let's review a couple of our examples.

```python
import pandas as pd
display(
    pd.DataFrame(
        results.tables["eval_results_table"]
    ).loc[0:1, ["inputs", "outputs", "rouge1/v1/score"]]
)
```

![image.png](Benchmark%20Evaluation/image.png)

## **Step 4: Comparing LLM Performance**

In practice, we will frequently be comparing LLMs (or larger AI systems) against one another when determining which is the best for our use case. As a result of this, it's important to become familiar with comparing these solutions.

In the below cell, we demonstrate computing the same metrics using the same reference dataset – but this time, we're summarizing using a system that utilizes a different LLM.

**Note:** This time, we're going to read our reference dataset from Delta.

```python
# A compare custom function to iterate through our eval DF
def challenger_query_iteration(inputs):
    answers = []

    for index, row in inputs.iterrows():
        completion = challenger_query_summary_system(row["inputs"])
        answers.append(completion)

    return answers

# Compute challenger results
challenger_results = mlflow.evaluate(
    challenger_query_iteration,           # iterative function from above
    eval_data.head(50),
    targets="writer_summary",             # column with expected or "good" output
    model_type="text-summarization"       # type of model or task
)
```

```
challenger_results.metrics
```

```
{'toxicity/v1/mean': 0.007314986182900611,
'toxicity/v1/variance': 0.0012159895310149657,
'toxicity/v1/p90': 0.0004055066645378248,
'toxicity/v1/ratio': 0.0,
'flesch_kincaid_grade_level/v1/mean': 18.130577282528538,
'flesch_kincaid_grade_level/v1/variance': 9.42942955258709,
'flesch_kincaid_grade_level/v1/p90': 21.374730983302413,
'ari_grade_level/v1/mean': 20.45253157595909,
'ari_grade_level/v1/variance': 17.134344958206945,
'ari_grade_level/v1/p90': 24.851295454545458,
'rouge1/v1/mean': 0.31120089485580793,
'rouge1/v1/variance': 0.008292891364030238,
'rouge1/v1/p90': 0.41960132890365454,
'rouge2/v1/mean': 0.10769177269404151,
'rouge2/v1/variance': 0.00566568513311354,
'rouge2/v1/p90': 0.22605671482075979,
'rougeL/v1/mean': 0.2041075345021433,
'rougeL/v1/variance': 0.005251671550291438,
'rougeL/v1/p90': 0.28571428571428575,
'rougeLsum/v1/mean': 0.2041075345021433,
'rougeLsum/v1/variance': 0.005251671550291438,
'rougeLsum/v1/p90': 0.28571428571428575}
```

And let's compare in the MLflow UI, looking at the experiment's **Chart** tab.

**Note:** We can filter specifically to ROUGE metrics.