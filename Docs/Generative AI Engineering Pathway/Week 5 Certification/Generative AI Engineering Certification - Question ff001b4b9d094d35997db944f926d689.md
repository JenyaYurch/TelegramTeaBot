# Generative AI Engineering Certification - Questions and Correct Answers

This document contains all 62 questions from the Generative AI Engineering certification exam with their correct answers, organized by question number.

---

## Question 1

**Design a prompt that requires a specifically formatted response.**

A Generative AI Engineer needs to design a prompt for an LLM that will extract product names from customer reviews and return them as a JSON object with a key 'Product'. Which prompt design best achieves this goal?

**Options:**

A. "Extract product names from the following review: {review_text}. Return as JSON: {'Product': 'name'}."

B. "Summarize the review and list product names."

C. "What products are mentioned in this review? Give me a list."

D. "Can you find any product names in {review_text}?"

**Correct Answer:** A

---

## Question 2

**Apply a chunking strategy for a given document structure and model constraints.**

A Generative AI Engineer is preparing a large corpus of legal documents for a RAG system. The chosen LLM has a context window of 2000 tokens. The engineer wants to ensure that each chunk retains sufficient legal context and avoids splitting critical sentences. Which chunking strategy is most appropriate?

**Options:**

A. Fixed-size chunking of 1500 tokens with no overlap.

B. Context-aware chunking by legal paragraphs and sections, with a small overlap to maintain continuity.

C. Chunking by individual sentences to maximize granularity, with a large overlap.

D. Summarizing large sections first, then chunking the summaries into 100-token pieces

**Correct Answer:** B

---

## Question 3

**Implement LLM guardrails to prevent negative outcomes.**

A company is deploying a customer-facing GenAI application. They are concerned about the model generating inappropriate or harmful responses. Which method is most effective for implementing robust LLM guardrails?

**Options:**

A. Rely solely on prompt engineering by adding instructions like "Do not generate harmful content."

B. Implement post-processing tools to filter model outputs and establish guardrails using specialized models like Llama Guard.

C. Fine-tune the LLM on a dataset of only safe and appropriate content.

D. Increase the model's temperature parameter to reduce deterministic harmful outputs

**Correct Answer:** B

---

## Question 4

**Choose the basic elements needed to create a RAG application.**

A Generative AI Engineer is preparing to build a Retrieval-Augmented Generation (RAG) application on Databricks. Which combination of elements is essential for setting up the core RAG architecture?

**Options:**

A. A custom-trained SLM, a Transformer encoder, and a SQL database.

B. A pre-trained LLM, a multi-modal generator, and a GPU cluster for training.

C. An embedding model, a vector database (e.g., Mosaic AI Vector Search), a retriever, and a generative LLM.

D. A sentiment analysis model, a rule-based expert system, and a Python REPL tool.

**Correct Answer:** C

---

## Question 5

**Use legal/licensing requirements for data sources to avoid legal risk.**

A company plans to use a publicly available LLM for a commercial product. To mitigate legal risks, particularly concerning intellectual property, what is the most crucial step they should take regarding the LLM?

**Options:**

A. Assume that all publicly available LLMs are free for commercial use without any restrictions.

B. Obtain a general-purpose AI security framework for overall risk management.

C. Carefully review the model's license to understand permissible usage and any associated restrictions or intellectual property implications.

D. Only use data for training that is entirely internal to the company to avoid copyright issues.

**Correct Answer:** C

---

## Question 6

**Select an LLM choice based on quantitative evaluation metrics.**

A team is evaluating several LLMs for a summarization task. They need to quantify how well the generated summaries align with human-written reference summaries. Which quantitative evaluation metric is most appropriate for this purpose?

**Options:**

A. Perplexity

B. Toxicity

C. ROUGE

D. BLEU

**Correct Answer:** C

---

## Question 7

**Apply a chunking strategy for given document structure and model constraints.**

A Generative AI Engineer is loading 150 million embeddings into a vector database that takes a maximum of 100 million. Which TWO actions can they take to reduce the record count?

**Options:**

A. Increase the document chunk size

B. Decrease the overlap between chunks

C. Decrease the document chunk size

D. Increase the overlap between chunks

E. Use a smaller embedding model

**Correct Answer:** A, B

---

## Question 8

**Improve GenAI application performance.**

A Generative AI Engineer is assessing the responses from a customer-facing GenAI application that they are developing to assist in selling automotive parts. The application requires the customer to explicitly input account_id and transaction_id to answer questions. After initial launch, the customer feedback was that the application did well on answering order and billing details, but failed to accurately answer shipping and expected arrival date questions. Which of the following receivers would improve the application's ability to answer these questions?

**Options:**

A. Create a vector store that includes the company shipping policies and payment terms for all automotive parts

B. Create a feature store table with transaction_id as primary key that is populated with invoice data and expected delivery date

C. Provide examples data for expected arrival dates as a tuning dataset, then periodically fine-tune the model so that it has updated shipping information

D. Amend the chat prompt to input when the order was placed and instruct the model to add 14 days to that as no shipping method is expected to exceed 14 days

**Correct Answer:** B

---

## Question 9

**Text extraction from image files.**

A Generative AI Engineer is building a RAG application that will rely on context retrieved from source documents that have been scanned and saved as image files in formats like .jpeg or .png. They want to develop a solution using the least amount of lines of code. Which Python package should be used to extract the text from the source documents?

**Options:**

A. beautifulsoup

B. scrapy

C. pytesseract

D. pyquery

**Correct Answer:** C

---

## Question 10

**Model selection based on cost and latency constraints.**

A Generative AI Engineer is creating a LLM-based application. The documents for its retriever have been chunked to a maximum of 512 tokens each. The Generative AI Engineer knows that cost and latency are more important than quality for this application. They have several context length levels to choose from. Which will fulfill their need?

**Options:**

A. context length 512: smallest model is 0.13GB with and embedding dimension 384

B. context length 514: smallest model is 0.44GB and embedding dimension 768

C. context length 2048: smallest model is 11GB and embedding dimension 2560

D. context length 32768: smallest model is 14GB and embedding dimension 4096

**Correct Answer:** A

---

## Question 11

**NLP task categorization.**

A Generative AI Engineer would like to build an application that can update a memo field that is about a paragraph long to just a single sentence gist that shows intent of the memo field, but fits into their application front end. With which Natural Language Processing task category should they evaluate potential LLMs for this application?

**Options:**

A. text2text Generation

B. Sentencizer

C. Text Classification

D. Summarization

**Correct Answer:** D

---

## Question 12

**Agent Framework components.**

A Generative AI Engineer is designing an AI agent to act as a financial advisor, capable of gathering real-time stock prices, company financials, and news sentiment before providing investment advice. Which TWO components are essential for enabling this agent to dynamically achieve its task without hard-coded sequences?

**Options:**

A. Context window and summarization.

B. Pre-defined intents and fixed workflows.

C. LLM (Brain) and Tools.

D. Static knowledge base and prompt templates.

**Correct Answer:** C

---

## Question 13

**Filter extraneous content in RAG applications.**

A Generative AI Engineer is preparing a dataset of scanned internal company documents for a RAG application. The documents contain sensitive Personal Identifiable Information (PII) like employee IDs and financial records, as well as irrelevant elements such as page numbers and watermarks. To ensure data quality and privacy, which TWO actions should be prioritized?

**Options:**

A. Apply fixed-size chunking and high overlap to all documents.

B. Implement entity masking for PII and remove irrelevant content like headers and footers.

C. Summarize large sections of documents before embedding.

D. Increase the embedding model's context window to handle long documents.

**Correct Answer:** B

---

## Question 14

**LLM selection based on application attributes.**

A startup is building a new code generation assistant for its internal development team. The primary requirements are high accuracy in generating Python code snippets and the ability to handle a broad range of programming queries. Cost efficiency is also a significant concern, leaning towards an open-source solution. Which LLM would be the most suitable choice?

**Options:**

A. Dolly 2.0, due to its instruction-following capabilities and commercial license.

B. Llama 2 70B Chat, as a general-purpose instruction-tuned model.

C. Mixtral-8x7B Instruct, known for its strong general language understanding.

D. DBRX Instruct, for its state-of-the-art performance in programming and open-source availability.

**Correct Answer:** D

---

## Question 15

**Vector Search index configuration.**

A Generative AI Engineer needs to set up a new Databricks Mosaic AI Vector Search index for a RAG application. The source data is already available in a Delta table with pre-calculated embeddings. The engineer wants the index to automatically update whenever the underlying Delta table changes. Which configuration option for creating the Vector Search index should they choose?

**Options:**

A. Direct Vector Access Index.

B. Delta Sync Index with embeddings computed by Databricks.

C. Delta Sync Index with self-managed embeddings.

D. Continuous Sync Mode with an external model.

**Correct Answer:** C

---

## Question 16

**Legal/licensing considerations for foundation models.**

A company is developing a GenAI product and is considering using a foundation model available on a public model hub. What is the most important legal/licensing consideration they must address to avoid future legal risks?

**Options:**

A. The model's training methodology to ensure it aligns with internal AI development guidelines.

B. The model's perplexity score to ensure high-quality output for their specific use case.

C. The model's inference latency to guarantee real-time performance in their application.

D. The model's license to confirm commercial use rights and understand any usage restrictions.

**Correct Answer:** D

---

## Question 17

**RAG application evaluation metrics.**

A Generative AI Engineer is evaluating a RAG application. They want to measure if the generated responses factually rely on the provided context and do not introduce information not present in the retrieved documents. Which evaluation metric should they prioritize?

**Options:**

A. Answer Relevancy.

B. Context Recall.

C. Faithfulness.

D. Context Precision.

**Correct Answer:** C

---

## Question 18

**Model evaluation methods for academic summarization.**

A Generative AI Engineer must evaluate the suitability of a model for summarizing academic research papers. The evaluation should consider semantic accuracy and domain relevance. What methods should they prioritize? (Choose two)

**Options:**

A. Evaluate token usage to optimize cost.

B. Perform human evaluation to assess the summaries for domain correctness.

C. Use ROUGE for content overlap and domain-specific metrics for semantic accuracy.

D. Use BLEU to measure similarity with reference texts.

E. Measure perplexity to evaluate fluency.

**Correct Answer:** B, C

---

## Question 19

**Cost-effective LLM application architecture.**

A Generative AI Engineer has been asked to build an LLM-based question-answering application. The application should take into account new documents that are frequently published. The engineer wants to build this application with the least cost, least development effort, and lowest operational cost. Which combination of chaining components and configuration meets these requirements?

**Options:**

A. For the application a prompt, an agent, and a fine-tuned LLM are required. The agent is used by the LLM to retrieve relevant content that is inserted into the prompt which is given to the LLM to generate answers.

B. For the application a prompt, a retriever, and an LLM are required. The retriever output is inserted into the prompt which is given to the LLM to generate answers.

C. The LLM needs to be frequently fine-tuned with the new documents in order to provide the most up-to-date answers.

D. For the question-answering application, prompt engineering and an LLM are required to generate answers.

**Correct Answer:** B

---

## Question 20

**Filtering irrelevant information in RAG applications.**

A Generative AI Engineer is building a RAG application that answers questions about internal documents for SnoPen AI. The source documents may contain irrelevant content, such as ads or non-company-specific information. Which approach is advisable to filter irrelevant information?

**Options:**

A. Keep all articles because the RAG application needs to understand non-company content to avoid answering questions about them.

B. Include in the system prompt that the application is not supposed to answer any questions unrelated to SnoPen AI.

C. Include in the system prompt that any information it sees will be about SnoPen AI, even if no data filtering is performed.

D. Consolidate all SnoPen AI-related documents into a single chunk in the vector database.

**Correct Answer:** B

---

## Question 21

**Cost-efficient RAG application development.**

A small and cost-conscious startup in cancer research wants to build a RAG application using Foundation Model APIs. How can they build a quality application while remaining cost-efficient?

**Options:**

A. Limit the number of queries a customer can send per day.

B. Use the largest LLM for best performance.

C. Pick a smaller LLM that is domain-specific.

D. Limit the number of relevant documents available for retrieval.

**Correct Answer:** C

---

## Question 22

**Text extraction tools for HTML documents.**

A Generative AI Engineer is tasked with extracting content from a set of HTML-based user manuals. The manuals contain product details in nested tables. What is the most suitable tool for text extraction? (Choose two)

**Options:**

A. pdfplumber for extracting table data.

B. BeautifulSoup for parsing HTML and extracting text from structured elements.

C. LXML for faster parsing and processing of large HTML documents.

D. pytesseract for OCR-based text extraction.

E. PyPDF2 for reading text from user manuals.

**Correct Answer:** B, C

---

## Question 23

**LangChain LLMChain configuration.**

A Generative AI Engineer is testing a simple prompt template in LangChain but is getting an error. Assuming the API key was properly defined, what change does the Generative AI Engineer need to make to fix their chain?

**Options:**

A. Initialize LLMChain with both PromptTemplate and LLM instance

B. Format the prompt template directly without LLMChain

C. Initialize LLMChain with only the prompt template

D. Include the LLM in the PromptTemplate initialization

**Correct Answer:** A

---

## Question 24

**Model deployment on Databricks.**

A Generative AI Engineer has trained an LLM on Databricks and wants to deploy it. What is the easiest process for deploying the model on Databricks?

**Options:**

A. Wrap the LLM into a Flask app and serve using Gunicorn.

B. Log the model as a pickle object, upload to Unity Catalog Volume, register it with MLflow, and start a serving endpoint.

C. Log the model using MLflow during training, directly register it to Unity Catalog using the MLflow API, and start a serving endpoint.

D. Save the model locally, build a Docker image, and run a Docker container.

**Correct Answer:** C

---

## Question 25

**Chunking strategy for legal texts.**

A Generative AI Engineer is tasked with chunking and indexing legal texts for a RAG application. The legal texts contain lengthy sections, some exceeding token limits. What is the best chunking strategy?

**Options:**

A. Split the text into logical sections based on headings and subheadings, ensuring chunks remain under token limits.

B. Overlap all chunks by 30% to ensure context preservation.

C. Split the text into equal-sized chunks without considering structure.

D. Process each document as a single chunk.

**Correct Answer:** A

---

## Question 26

**Improving LLM output tone and style.**

A Generative AI Engineer is building a system that generates poem-like article summaries (e.g., haikus). The output doesn't match the desired tone or style. Which approach will NOT improve the response?

**Options:**

A. Use a neutralizer to normalize the tone and style of the underlying documents.

B. Provide the LLM with a prompt that explicitly instructs it to generate text in the desired tone and style.

C. Include few-shot examples in the prompt to the LLM.

D. Fine-tune the LLM on a dataset of desired tone and style.

**Correct Answer:** A

---

## Question 27

**Vector Search setup with Databricks-managed embeddings.**

A Generative AI Engineer is using code to test setting up a vector store with Databricks Vector Search Client. Assuming they intend to use Databricks-managed embeddings with the default embedding model, what should be the next logical function call after creating an endpoint?

**Options:**

A. vsc.create_direct_access_index()

B. vsc.create_delta_sync_index()

C. vsc.similarity_search()

D. vsc.get_index()

**Correct Answer:** B

---

## Question 28

**LLM application safety measures.**

A Generative AI Engineer is developing an LLM application that users can use to generate personalized birthday poems based on their names. Which technique would be most effective in safeguarding the application, given the potential for malicious user inputs?

**Options:**

A. Ask the LLM to remind the user that the input is malicious but continue the conversation with the user

B. Reduce the time that the users can interact with the LLM

C. Implement a safety filter that detects any harmful inputs and ask the LLM to respond that it is unable to assist

D. Increase the amount of compute that powers the LLM to process input faster

**Correct Answer:** C

---

## Question 29

**Multi-step LLM workflow library.**

What is the most suitable library for building a multi-step LLM-based workflow?

**Options:**

A. Pandas

B. TensorFlow

C. LangChain

D. PySpark

**Correct Answer:** C

---

## Question 30

**Secure credential management in MLflow deployments.**

A Generative AI Engineer is tasked with deploying an application that takes advantage of a custom MLflow Pyfunc model to return some interim results. How should they configure the endpoint to pass the secrets and credentials?

**Options:**

A. Use spark.conf.set()

B. Add credentials using environment variables

C. Pass variables using the Databricks Feature Store API

D. Pass the secrets in plain text

**Correct Answer:** B

---

## Question 31

**Healthcare chatbot appropriate responses.**

A Generative AI Engineer is developing a patient-facing healthcare-focused chatbot. Given the input: "I have been experiencing severe headaches and dizziness for the past two days," which response is most appropriate?

**Options:**

A. Please provide your age, recent activities, and any other symptoms you have noticed along with your headaches and dizziness.

B. Here are a few relevant articles for your browsing. Let me know if you have questions after reading them.

C. Please call your local emergency services.

D. Headaches can be tough. Hope you feel better soon!

**Correct Answer:** C

---

## Question 32

**Real-time data integration architecture.**

A Generative AI Engineer is creating an application requiring up-to-date news articles and stock prices. How should they architect the system?

**Options:**

A. Download and store news articles and stock prices in a vector store. Use a RAG architecture to retrieve and generate responses at runtime.

B. Query the Delta table for stock prices and use an LLM to generate search queries for stock volatility analysis.

C. Use an LLM to summarize news articles and lookup stock tickers to find stock prices.

D. Create an agent with tools for SQL querying of Delta tables and web searching. Provide retrieved values to the LLM for response generation.

**Correct Answer:** D

---

## Question 33

**Controlling LLM output format.**

A Generative AI Engineer is creating an LLM system that retrieves news articles from the year 1918 related to a user query and summarizes them. However, the summaries often include explanations of how they were generated, which is undesirable. Which change should the engineer implement to resolve this?

**Options:**

A. Split the LLM output by newline characters to truncate away the summarization explanation.

B. Tune the chunk size of news articles or experiment with different embedding models.

C. Provide few-shot examples of desired output format to the system and/or user prompt.

D. Revisit their document ingestion logic, ensuring that the news articles are being ingested properly.

**Correct Answer:** C

---

## Question 34

**Agent-based LLM system design.**

A Generative AI Engineer is creating an agent-based LLM system for their favorite monster truck team. The system can answer text-based questions about the team, look up event dates via an API call, or query tables on the team's latest standings. How could the Generative AI Engineer best design these capabilities into their system?

**Options:**

A. Ingest PDF documents about the monster truck team into a vector store and query it in a RAG architecture.

B. Write a system prompt for the agent listing available tools and bundle it into an agent system that runs a number of calls to solve a query.

C. Build a system prompt with all possible event dates and table information in the system prompt. Use a RAG architecture to lookup generic text questions and otherwise leverage the information in the system prompt.

D. Instruct the LLM to respond with "RAG," "API," or "TABLE" depending on the query, then use text parsing and conditional statements to resolve the query.

**Correct Answer:** B

---

## Question 35

**Data privacy compliance measures.**

A Generative AI Engineer is tasked with deploying a RAG application for customer support that integrates LLMs and a vector store. The application must comply with data privacy regulations. What compliance measures are critical? (Choose two)

**Options:**

A. Allow unrestricted access to the application during initial deployment.

B. Use API key authentication to control access to the application.

C. Encrypt data at rest and in transit to protect sensitive information.

D. Skip encryption and rely on private network access.

E. Use public vector stores to simplify storage.

**Correct Answer:** B, C

---

## Question 36

**Team member matching system architecture.**

A Generative AI Engineer is building a Generative AI system to recommend the best-matched team member for newly scoped projects. The match must consider project date availability and profile alignment with the project scope. Both the employee profile and project scope are stored as unstructured text. What system architecture should they use?

**Options:**

A. Create a tool for finding team member availability given project dates and another tool that uses an LLM to extract keywords from project scopes. Iterate through available team members' profiles and perform keyword matching to find the best available team member.

B. Create a tool for finding available team members given project dates. Embed team profiles into a vector store and use the project scope and filtering to perform retrieval to find the available best-matched team members.

C. Create a tool for finding available team members given project dates. Embed all project scopes into a vector store, perform a retrieval using team member profiles to find the best team member.

D. Create a tool to find available team members given project dates. Create a second tool that can calculate a similarity score for a combination of team member profile and the project scope. Iterate through the team members and rank by best score to select a team member.

**Correct Answer:** B

---

## Question 37

**Open-source LLM with large context window.**

A Generative AI Engineer is tasked with developing an application that is based on an open-source large language model (LLM). They need a foundation LLM with a large context window. Which model fits this need?

**Options:**

A. DistilBERT

B. DBRX

C. MPT-30B

D. Llama2-70B

**Correct Answer:** C

---

## Question 38

**Restaurant booking assistant input/output design.**

A Generative AI Engineer wants to build an LLM-based solution to help a restaurant improve its online customer experience with bookings by automatically handling common customer inquiries. Which input/output pair will support their goal?

**Options:**

A. Input: Online chat logs; Output: Buttons that represent choices for booking details

B. Input: Customer reviews; Output: Classify review sentiment

C. Input: Online chat logs; Output: Group the chat logs by users, followed by summarizing each user's interactions

D. Input: Online chat logs; Output: Cancellation options

**Correct Answer:** A

---

## Question 39

**PDF text extraction with minimal code.**

A Generative AI Engineer is building a RAG application that will rely on context retrieved from source documents that are currently in PDF format. These PDFs can contain both text and images. They want to develop a solution using the least amount of lines of code. Which Python package should be used to extract the text from the source documents?

**Options:**

A. numpy

B. flask

C. unstructured

D. beautifulsoup

**Correct Answer:** C

---

## Question 40

**Legal contract risk evaluation system tools.**

A Generative AI Engineer is tasked with designing a reasoning system that evaluates legal contracts for potential risks. The system must highlight risky clauses, propose alternative language, and summarize key terms. What tools should be included? (Choose two)

**Options:**

A. A retrieval system to fetch legal precedents or alternative clause templates.

B. A classification model to categorize clauses by risk level.

C. A decision tree to guide users through contract sections.

D. A visualization tool to highlight risky clauses interactively.

E. An embedding model to semantically analyze contract clauses.

**Correct Answer:** A, E

---

## Question 41

**Code generation model selection.**

A team wants to serve a code generation model as an assistant for their software developers. It should support multiple programming languages. Quality is the primary objective. Which of the Databricks Foundation Model APIs, or models available in the Marketplace, would be the best fit?

**Options:**

A. CodeLlama-34B

B. MPT-7b

C. Llama2-70b

D. BGE-large

**Correct Answer:** A

---

## Question 42

**Gaming chatbot engagement metrics.**

A Generative AI Engineer is designing a chatbot for a gaming company to engage users during online gameplay. Which metric would help increase engagement and retention?

**Options:**

A. Repetition of responses

B. Randomness

C. Lack of relevance

D. Diversity of responses

**Correct Answer:** D

---

## Question 43

**Chatbot evaluation criteria.**

A Generative AI Engineer must evaluate prompt-response pairs for a customer support chatbot. What criteria are most important to ensure alignment with the model's task? (Choose two)

**Options:**

A. Random sampling of responses for variety.

B. Prompt verbosity to provide context.

C. Token usage efficiency to reduce computational costs.

D. Response completeness, addressing all aspects of the query.

E. Prompt relevance to the customer's query.

**Correct Answer:** D, E

---

## Question 44

**Multi-step chatbot workflow design.**

A Generative AI Engineer received business requirements for an external chatbot that needs to know what types of questions the user asks and routes to appropriate models to answer the questions. What is an ideal workflow for such a chatbot?

**Options:**

A. There should be two different chatbots handling different types of user queries.

B. The chatbot should only process payments.

C. The chatbot should only look at previous event information.

D. The chatbot should be implemented as a multi-step LLM workflow. First, identify the type of question asked, then route the question to the appropriate model.

**Correct Answer:** D

---

## Question 45

**Financial news relevance filtering.**

A Generative AI Engineer is building a system which will answer questions on latest stock news articles. Which will NOT help with ensuring the outputs are relevant to financial news?

**Options:**

A. Increase the compute to improve processing speed of questions to allow greater relevancy analysis.

B. Implement a profanity filter to screen out offensive language.

C. Incorporate manual reviews to correct any problematic outputs prior to sending to the users.

D. Implement a comprehensive guardrail framework that includes policies for content filters tailored to the finance sector.

**Correct Answer:** B

---

## Question 46

**Improving RAG response completeness.**

A Generative AI Engineer is developing a RAG application for a large dataset of customer support tickets. However, the application is producing incomplete responses, where the answers are cut off or lack sufficient detail. What strategy should the engineer apply to mitigate this issue? (Choose two)

**Options:**

A. Increase the chunk size of documents to reduce fragmentation of context.

B. Decrease the chunk size of documents to ensure more manageable context for the LLM.

C. Use a larger embedding model to improve the quality of embeddings and document retrieval.

D. Limit the number of retrieved chunks to minimize response errors.

E. Add segment labels (e.g., section headers) to the chunks to improve context relevance during retrieval.

**Correct Answer:** B, E

---

## Question 47

**Meal plan chatbot input augmentation.**

A Generative AI Engineer is tasked with augmenting user inputs for a chatbot that generates meal plans. The system must use user-provided ingredients and dietary restrictions to recommend meals. How should the input be augmented? (Choose two)

**Options:**

A. Train a rule-based system for fixed meal plan recommendations.

B. Add examples of similar meal plans in the prompt.

C. Use a classification model to categorize user inputs.

D. Summarize user inputs to condense key points.

E. Include additional context, such as portion sizes and meal preferences, in the prompt.

**Correct Answer:** B, E

---

## Question 48

**Secure development environment data access.**

A Generative AI Engineer is tasked with enhancing a RAG application that uses customer transaction data stored in Delta tables in the production environment. The team needs to test changes in the development environment using realistic data without compromising security or affecting production performance. What is the best approach in Databricks?

**Options:**

A. Use Databricks' Delta Sharing to provide limited query access to the production Delta table from the development environment.

B. Use Databricks' Unity Catalog to create a development-specific view of the production data with access controls and data masking for sensitive fields.

C. Point the development environment directly to the production Delta table for real-time testing.

D. Copy the entire Delta table into the development environment without any modifications.

E. Use a synthetic dataset generated within Databricks that mimics the schema and general characteristics of production data.

**Correct Answer:** B

---

## Question 49

**RAG system performance evaluation.**

A Generative AI Engineer created a RAG application for employees to retrieve answers from an internal knowledge base. Now they want to formally evaluate the system's performance. How should they evaluate the system?

**Options:**

A. Use cosine similarity score to comprehensively evaluate the quality of the final generated answers.

B. Use an LLM-as-a-judge to evaluate the quality of the final answers generated.

C. Curate a dataset to test retrieval and generation separately. Use MLflow's built-in evaluation metrics for evaluation.

D. Benchmark multiple LLMs with the same data and pick the best LLM for the job.

**Correct Answer:** C

---

## Question 50

**JSON extraction prompt design.**

A Generative AI Engineer would like an LLM to generate formatted JSON from emails. They need to write a prompt that will extract the relevant information in JSON format with the highest level of output accuracy. Which prompt will achieve this?

**Options:**

A. You will receive customer emails and need to extract date, sender email, and order ID. Return the extracted information in a human-readable format.

B. You will receive customer emails and need to extract date, sender email, and order ID. Return the extracted information in JSON format.

C. You will receive customer emails and need to extract date, sender email, and order ID. Return the extracted information in JSON format. Here's an example: {"date": "April 16, 2024", "sender_email": "[john.doe@example.com](mailto:john.doe@example.com)", "order_id": "ORD98765"}.

D. You will receive customer emails and need to extract date, sender email, and order ID. You should return the date, sender email, and order ID information in JSON format.

**Correct Answer:** C

---

## Question 51

**Translation quality evaluation metric.**

A Generative AI Engineer is evaluating the quality of translations generated by an LLM-based translation application. Which metric should they use to assess the accuracy of the translations?

**Options:**

A. BLEU

B. ROUGE

C. Perplexity

D. Cosine Similarity

**Correct Answer:** A

---

## Question 52

**Prompt preprocessing methods.**

What is an effective method to preprocess prompts using custom code before sending them to an LLM?

**Options:**

A. Directly modify the LLM's internal architecture to include preprocessing steps

B. Write an MLflow PyFunc model that has a separate function to process the prompts

C. It is better not to introduce custom code to preprocess prompts as the LLM has not been trained with examples of the preprocessed prompts

D. Rather than preprocessing prompts, it's more effective to postprocess the LLM outputs to align the outputs to desired outcomes

**Correct Answer:** B

---

## Question 53

**Model selection for confidential applications.**

A Generative AI Engineer is tasked with developing a RAG application for a small internal group of experts at their company. The application must answer sensitive and confidential questions using an internal knowledge base. High-quality answers are a priority, while latency and throughput are not concerns due to the small user group. Regulatory requirements prohibit transmitting any information to third parties. Which model meets all the requirements?

**Options:**

A. OpenAI GPT-4

B. Dolly 1.5B

C. Llama2-70B

D. BGE-large

**Correct Answer:** C

---

## Question 54

**Query preprocessing pipeline development.**

A Generative AI Engineer is tasked with developing a preprocessing pipeline for a custom LLM application that normalizes user queries and removes unnecessary symbols. Which approach should they use?

**Options:**

A. Use a Spark job to normalize and preprocess user queries.

B. Use a Delta Live Table to preprocess user queries before passing them to the LLM.

C. Write a PyFunc model to implement the preprocessing logic and integrate it with the LLM application.

D. Fine-tune the LLM to preprocess the user queries internally.

**Correct Answer:** C

---

## Question 55

**Vector Search index storage optimization.**

A Generative AI Engineer has successfully chunked unstructured documents and wants to store the chunks in a Vector Search index. The current dataframe has columns for the original document name and an array of text chunks. What is the most performant way to store this dataframe?

**Options:**

A. First create a unique identifier for each document, then save to a Delta table.

B. Store each chunk as an independent JSON file in Unity Catalog Volume.

C. Flatten the dataframe to one chunk per row, create a unique identifier for each row, and save to a Delta table.

D. Split the data into train and test sets, create a unique identifier for each document, then save to a Delta table.

**Correct Answer:** C

---

## Question 56

**Real-time data access for live platforms.**

A Generative AI Engineer is designing an LLM-powered live sports commentary platform that provides real-time updates and analyses. This platform aims to generate summaries based on live game scores, rather than relying on potentially outdated articles. Which tool will enable access to real-time data for generating these game analyses?

**Options:**

A. Foundation Model APIs

B. Feature Serving

C. DatabricksIQ

D. AutoML

**Correct Answer:** B

---

## Question 57

**RAG application development sequence.**

A Generative AI Engineer is designing a RAG application to help users answer questions about technical regulations as they learn a new sport. What sequence of steps should they follow to build and deploy this application?

**Options:**

A. User submits queries against an LLM → Ingest documents from a source → Index the documents and save to Vector Search → LLM retrieves relevant documents → LLM generates a response → Evaluate model → Deploy it using Model Serving.

B. Ingest documents from a source → Index the documents and save to Vector Search → User submits queries against an LLM → LLM retrieves relevant documents → LLM generates a response → Evaluate model → Deploy it using Model Serving.

C. Ingest documents from a source → Index the documents and save to Vector Search → User submits queries against an LLM → LLM retrieves relevant documents → Evaluate model → LLM generates a response → Deploy it using Model Serving.

D. Ingest documents from a source → Index the documents and save to Vector Search → Evaluate model → Deploy it using Model Serving.

**Correct Answer:** B

---

## Question 58

**ML experiment tracking and deployment.**

A Generative AI Engineer is developing a fraud detection system for an e-commerce platform. The system uses an LLM to flag suspicious transactions based on textual descriptions, customer history, and transaction metadata. The engineer wants to track multiple model experiments, record performance metrics, and ensure the selected model can be easily deployed for production. Which approach should they use?

**Options:**

A. Use a spreadsheet to manually record experiment results and maintain a log of model configurations.

B. Use a cloud-based document management system to track experiments and deployment steps.

C. Use TensorFlow's built-in logging and deployment tools.

D. Write custom Python scripts to store experiment logs in a local file system and deploy the model using Flask.

E. Use MLflow to log model experiments, track performance metrics, and streamline deployment to production.

**Correct Answer:** E

---

## Question 59

**Summarization quality evaluation.**

A Generative AI Engineer is building an LLM application that generates summaries of technical research articles. Which metric should they use to evaluate the quality of the summaries?

**Options:**

A. ROUGE

B. Latency

C. BLEU

D. Word Count

**Correct Answer:** A

---

## Question 60

**Cost-effective deployment strategy.**

A Generative AI Engineer deployed an application but found that request volume is insufficient for provisioned throughput. How can they ensure cost-effectiveness for deployment?

**Options:**

A. Throttle incoming request batches manually to avoid rate-limiting issues.

B. Switch to using External Models instead.

C. Change to a model with fewer parameters to reduce hardware constraints.

D. Deploy the model using pay-per-token throughput as it comes with cost guarantees.

**Correct Answer:** D

---

## Question 61

**HR documentation RAG system.**

A Generative AI Engineer has been asked to design an LLM-based application that answers employee HR questions using HR PDF documentation. Which set of high-level tasks should the Generative AI Engineer's system perform?

**Options:**

A. Calculate averaged embeddings for each HR document, compare embeddings to user query to find the best document. Pass the best document with the user query into an LLM with a large context window to generate a response to the employee.

B. Create an interaction matrix of historical employee questions and HR documentation. Use ALS to factorize the matrix and create embeddings. Calculate the embeddings of new queries and use them to find the best HR documentation. Use an LLM to generate a response to the employee question based upon the documentation retrieved.

C. Split HR documentation into chunks and embed into a vector store. Use the employee question to retrieve best-matched chunks of documentation, and use the LLM to generate a response to the employee based upon the documentation retrieved.

D. Use an LLM to summarize HR documentation. Provide summaries of documentation and user query into an LLM with a large context window to generate a response to the user.

**Correct Answer:** C

---

## Question 62

**Call classification prompt formatting.**

A Generative AI Engineer interfaces with an LLM designed to output "In Stock" if the product is available or "Out of Stock" if not. The engineer needs to implement a prompt to format the output correctly for call classification labels. Which prompt is most suitable?

**Options:**

A. You will be given a customer call transcript where the customer inquires about product availability. Respond with "In Stock" if the product is available or "Out of Stock" if not.

B. Respond with "Out of Stock" if the customer asks for a product.

C. You will be given a customer call transcript where the customer asks about product availability. The outputs are either "In Stock" or "Out of Stock." Format the output in JSON, for example: {"call_id": "123", "label": "In Stock"}.

D. Respond with "In Stock" if the customer asks for a product.

**Correct Answer:** C

---