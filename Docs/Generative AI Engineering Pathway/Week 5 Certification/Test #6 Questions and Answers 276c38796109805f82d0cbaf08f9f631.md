# Test #6: Questions and Answers

Below are the questions with choices. Correct answers are highlighted.

---

### Question 1

A Generative AI Engineer must filter a dataset of emails for a RAG application that extracts customer complaints. Many emails contain greetings, sign-offs, and irrelevant information. What is the best preprocessing step?

- Group emails based on their similarity score before filtering.
- Retain all text to preserve context.
- ✅ **Remove standard greetings and sign-offs during preprocessing.**
- Exclude emails shorter than 50 words.

---

### Question 2

A Generative AI Engineer is building a travel chatbot. The chatbot must answer user queries about destinations, suggest activities, and recommend accommodations. What is the best model task for this use case?

- ✅ **Retrieval-augmented generation (RAG)**
- Summarization
- Text classification
- Named entity recognition

---

### Question 3

A Generative AI Engineer must deploy a Retrieval-Augmented Generation (RAG) application for technical documentation. What is the first step in the deployment process?

- Configure the endpoint for inference.
- Fine-tune the LLM for summarization.
- ✅ **Create vector embeddings for the technical documents.**
- Register the model in Unity Catalog.

---

### Question 4

A team is deploying a RAG application to assist in legal document review. The application frequently retrieves irrelevant documents despite using embeddings. What adjustment should the engineer prioritize to improve document retrieval accuracy?

- ✅ **Use a retriever optimized for semantic similarity and train the embedding model on domain-specific data.**
- Implement random sampling to generate diverse retrieval results.
- Add pre-trained classification models for better retrieval.
- Increase the chunk size of documents to include more context.

---

### Question 5

A Generative AI Engineer must deploy a Generative AI application that performs real-time language translation. Which factor is most critical for selecting the LLM?

- ✅ **Low latency and high translation accuracy.**
- High token limits.
- Large model size.
- Multilingual training data only.

---

### Question 6

A retrieval-based AI system retrieves too many irrelevant documents. What preprocessing step should an engineer prioritize?

- ✅ **Filter documents based on relevance metrics or keywords before passing them to the LLM.**
- Randomly remove some documents to reduce system load.
- Focus on documents with fewer tokens.
- Increase the document chunk size to include more context.

---

### Question 7

A Generative AI Engineer needs to deploy an LLM for product recommendations. The system must balance cost efficiency and response latency. What strategy should they implement?

- ✅ **Use a smaller fine-tuned model for inference while caching frequent queries.**
- Use the largest pre-trained model available.
- Deploy multiple models to process the same query simultaneously.
- Focus solely on reducing latency by increasing compute resources.

---

### Question 8

A Generative AI Engineer is deploying a RAG application for legal document analysis. The system must support multi-user access with restricted permissions. What access control measures should they implement?

- Deploy the application without access controls to simplify development.
- Use a shared access key for all users.
- ✅ **Use role-based access control (RBAC) to assign permissions based on user roles.**
- Rely on network-level restrictions without authentication.

---

### Question 9

A Generative AI Engineer is tasked with improving the quality of a RAG system by addressing inflammatory outputs in its responses. What is the most effective action to mitigate offensive outputs?

- Inform the user of the expected RAG behavior.
- Increase the frequency of upstream data updates.
- ✅ **Curate upstream data through manual review before ingestion.**
- Restrict access to the data sources to a limited number of users.

---

### Question 10

A Generative AI Engineer is building a pipeline for multi-turn dialogue generation in a customer support chatbot. Which approach minimizes errors over multiple turns?

- Reset the context after every turn.
- ✅ **Use memory or state tracking to retain user context across turns.**
- Use random sampling to increase diversity in responses.
- Limit dialogue length to a fixed number of turns.

---

### Question 11

A Generative AI Engineer needs to generate responses to user queries that align with a company’s branding and tone. What approach ensures the LLM aligns with these requirements? (Choose two)

- Train a classification model to label responses by tone.
- ✅ **Use metaprompts to explicitly define the desired tone and style.**
- Use a summarization model to simplify responses.
- ✅ **Fine-tune the LLM on company documents and communication guidelines.**
- Adjust the model temperature to achieve desired creativity.

---

### Question 12

A Generative AI Engineer needs to assess the quality of an LLM's output for generating product descriptions. What qualitative assessment should they focus on?

- ✅ **Relevance, creativity, and factual accuracy.**
- Length and style consistency.
- Number of unique words used.
- Response generation speed.

---

### Question 13

A Generative AI Engineer must create metaprompts for a language model to prevent generating toxic content in a social media moderation system. What should the metaprompts emphasize?

- ✅ **Contextual filtering to block any toxic or harmful phrases.**
- Random sampling to reduce repetition.
- Shorter prompts to minimize complexity.
- Response diversity to improve engagement.

---

### Question 14

A Generative AI Engineer is building a chatbot for troubleshooting software issues. What guardrail strategy can prevent the chatbot from suggesting harmful actions?

- ✅ **Use predefined filters to exclude unsafe or potentially harmful responses.**
- Prioritize response speed over accuracy.
- Allow the chatbot to generate unrestricted responses.
- Reduce the length of chatbot responses.

---

### Question 15

When designing a multi-turn chatbot, why is it important to track conversation state across turns?

- ✅ **To ensure context is preserved, leading to coherent and relevant responses.**
- To reduce response length by limiting context size.
- To prioritize speed over context.
- To increase randomness in responses.

---

### Question 16

A Generative AI Engineer must extract text from a batch of scanned legal documents in PNG format for training a RAG system. What is the best extraction tool for this task?

- PyPDF2 for reading scanned images.
- ✅ **pytesseract for OCR-based text extraction from images.**
- BeautifulSoup for parsing text.
- pdfplumber for parsing text.

---

### Question 17

A Generative AI Engineer is tasked with designing a multi-user application where different teams access the same LLM. How can the engineer ensure appropriate access controls?

- Enable all users to access the full application.
- Implement temperature settings for user-specific queries.
- Use encryption to restrict unauthorized actions.
- ✅ **Assign role-based permissions that control access to specific functionalities of the application.**

---

### Question 18

A Generative AI Engineer is tasked with designing a pipeline to generate personalized travel itineraries based on user preferences. The system must consider budget, preferred destinations, and activity types. What is the best approach? (Choose two)

- Use a summarization model to condense user inputs into concise descriptions.
- ✅ **Use an embedding model to represent user preferences and destinations contextually.**
- Use a classification model to categorize user preferences by travel type.
- ✅ **Use an LLM to generate complete itineraries tailored to user inputs.**
- Use a rule-based system to match users with predefined itineraries.

---

### Question 19

A Generative AI Engineer must design a prompt template for an agent that performs database queries. The template should expose available functions such as create_record, update_record, and delete_record. What prompt structure is most effective?

- Instruct the model to perform actions based on its training data.
- ✅ **Provide a list of available functions (create_record, update_record, delete_record) and instructions for using them.**
- Summarize the database schema and let the model infer functions.
- Use a generic instruction like "Manipulate database records as needed."

---

### Question 20

A Generative AI Engineer must deploy a Retrieval-Augmented Generation (RAG) application for e-commerce customer support. What are the critical steps to set up this system?

- ✅ **1. Generate embeddings for product descriptions → 2. Store embeddings in a Vector Search index → 3. Integrate the retriever with an LLM → 4. Deploy an endpoint for the pipeline.**
- 
    1. Train a classification model for product categories → 2. Deploy a retriever → 3. Summarize queries → 4. Store outputs.
- 
    1. Build a retriever → 2. Preprocess customer queries → 3. Deploy a summarizer → 4. Store embeddings in a database.
- 
    1. Fine-tune the LLM on customer reviews → 2. Build a retriever → 3. Generate embeddings → 4. Deploy the system.

---

### Question 21

A Generative AI Engineer needs to monitor the performance of a deployed LLM in production. What key metrics should they prioritize?

- Accuracy and F1 score.
- BLEU and perplexity.
- Token usage and input-output length ratios.
- ✅ **Latency, throughput, and error rate.**

---

### Question 22

A Generative AI Engineer has provisioned a throughput model serving endpoint for a RAG application. They want a native Databricks feature to log requests and responses. Which feature should they use?

- Vector Search
- Lakeview
- ✅ **Inference Tables**
- DBSQL

---

### Question 23

A Generative AI Engineer is evaluating the cost performance of a Databricks-deployed LLM system for a question-answering application. What are the most effective strategies to monitor and optimize costs? (Choose three)

- ✅ **Monitor token usage per query to identify cost-heavy operations.**
- ✅ **Scale GPU resources dynamically based on demand.**
- Fine-tune the LLM to handle higher throughput.
- Increase retrieval batch sizes to improve precision.
- ✅ **Use inference logging to analyze trends in cost and performance under high traffic.**

---

### Question 24

A Generative AI Engineer is building a RAG system to retrieve answers from legal documents. The documents include extraneous information like case timestamps and redundant metadata. What preprocessing strategy should they implement?

- ✅ **Filter out irrelevant metadata while retaining case-specific information like case names and citations.**
- Exclude documents with metadata entirely.
- Remove all metadata from the documents during preprocessing.
- Process all documents without filtering metadata to retain completeness.

---

### Question 25

A Generative AI Engineer is tasked with creating a pipeline to store structured text extracted from scanned receipts in Delta Lake tables. What sequence ensures consistency and efficiency?

- ✅ **Define a schema, apply OCR to extract text, and write structured data to Delta Lake using Spark.**
- Write raw extracted text into Delta Lake without defining a schema.
- Manually clean and load data into Delta Lake tables.
- Use regex on the raw text and write results directly to Delta Lake.

---

### Question 26

A Generative AI Engineer is tasked with filtering a dataset of academic papers for a RAG system. The papers include irrelevant sections like acknowledgments and appendices. What is the best approach?

- Use the entire paper to maximize context for retrieval.
- Retain all sections for completeness.
- ✅ **Filter out irrelevant sections like acknowledgments and appendices during preprocessing.**
- Merge all sections into a single document for consistency.

---

### Question 27

A Generative AI Engineer is building an AI tool for summarizing meeting transcripts. The tool must identify key points, action items, and decisions. What model task is best suited for this requirement?

- Text classification
- Sentiment analysis
- Named entity recognition
- ✅ **Text summarization**

---

### Question 28

A Generative AI Engineer is tasked with creating an AI pipeline to recommend movies based on user preferences. The recommendations must consider genres, user watch history, and ratings. How should the pipeline be structured?

- Use a summarization model to highlight key points from user preferences.
- Use a classification model to predict user ratings for movies.
- Use a rule-based system to match users with movies.
- ✅ **Use a retriever for user watch history and an LLM to generate personalized recommendations.**

---

### Question 29

A Generative AI Engineer is designing a QA system for a technical support platform. The system must include safeguards to avoid generating inaccurate troubleshooting steps. What is the most effective solution?

- ✅ **Implement LLM guardrails, such as verification steps and retrieval-based augmentation.**
- Train the LLM on technical manuals and support guides.
- Reduce the model’s temperature to limit randomness.
- Use a summarization model to condense troubleshooting guides.

---

### Question 30

A Generative AI Engineer needs to design a prompt for an LLM to provide personalized fitness advice. The advice should include a recommended workout routine, calorie target, and hydration tips. What is the most effective prompt?

- Summarize the user’s fitness goals into actionable steps.
- Generate fitness advice based on user data.
- Explain general fitness principles to the user.
- ✅ **Provide personalized fitness advice, including a workout routine, daily calorie target, and hydration tips, based on user inputs.**

---

### Question 31

A Generative AI Engineer must prepare text from a series of fragmented documents and write the chunked text into Delta Lake tables using Unity Catalog. What is the correct sequence of operations?

- Write all text as a single batch into Delta Lake tables without chunking.
- Define the schema after writing the data into Delta Lake tables.
- ✅ **Chunk the text → Define a Delta Lake schema → Batch the chunks → Write them into Delta Lake tables.**
- Use a summarization model to preprocess the text before storage.

---

### Question 32

A Generative AI Engineer is tasked with deploying an LLM in a RAG application on Databricks. The team needs to monitor both system performance and cost. Which combination of tools and techniques should they use? (Choose three)

- Fine-tuning the LLM on Databricks.
- ✅ **MLflow to track retrieval metrics like precision and recall.**
- ✅ **GPU utilization monitoring to optimize hardware performance.**
- Increasing context length to reduce token usage.
- ✅ **Inference logging to track token usage and response latency for each query.**

---

### Question 33

A Generative AI Engineer must ensure that their deployed RAG application adheres to enterprise compliance standards for data governance. What steps are critical? (Choose two)

- Rely only on LLMs without embedding models.
- Skip metadata configuration for deployed models.
- Use public vector stores to reduce costs.
- ✅ **Register all models to Unity Catalog for centralized governance.**
- ✅ **Use audit logs to track endpoint queries and responses.**

---

### Question 34

A Generative AI Engineer must design a chain for a chatbot that uses LangChain to process user inputs, retrieve relevant data, and generate conversational responses. What should the chain include? (Choose two)

- A summarization model to reduce response length.
- ✅ **A classifier to identify user intents for retrieval.**
- ✅ **A prompt template for structuring user inputs, a retriever for relevant data, and an LLM for generating responses.**
- Pretrained embeddings without retrievers.
- Hardcoded templates for fixed responses.

---

### Question 35

A Generative AI Engineer is building a RAG (Retrieval-Augmented Generation) system for a legal firm. The system retrieves relevant clauses from contracts and summarizes them for lawyers. Which component is most critical to ensure relevant clauses are retrieved?

- ✅ **Implement a vector database for semantic retrieval of clauses.**
- Build a rule-based system for clause extraction.
- Fine-tune an LLM for legal documents.
- Use a keyword-based search algorithm.

---

### Question 36

A Generative AI Engineer must evaluate a deployed RAG application using MLflow. Which evaluation metrics are most relevant?

- Latency and error rates.
- Throughput and cost per query.
- ✅ **Retrieval relevance metrics like precision and recall, and response accuracy metrics like BLEU or ROUGE.**
- Training loss and validation accuracy.

---

### Question 37

A Generative AI Engineer is tasked with coding a simple chain using LangChain to query a customer database. The chain must extract user details based on their email ID. What components are essential?

- A summarization model to condense query results.
- A classification model to categorize user emails.
- ✅ **A retriever to query the database, an LLM to process responses, and a prompt template for query generation.**
- A rule-based system for hardcoded email queries.

---

### Question 38

A Generative AI Engineer is designing a RAG application that ingests legal documents from multiple public sources. What governance steps should be taken to ensure legal compliance with the data sources?

- Use the data without licensing verification but cite the sources in application outputs.
- Assume all public data can be used commercially without verification.
- ✅ **Verify the licensing terms of each data source and ensure they permit commercial use.**
- Skip verifying licenses for non-commercial applications.

---

### Question 39

A Generative AI Engineer is designing an application to generate customer reviews based on feedback forms. Some inputs contain sensitive data. How should the engineer manage this?

- Use a summarization model to generalize sensitive details.
- Allow sensitive inputs but ensure the model avoids generating sensitive outputs.
- Process the feedback directly without masking and monitor the outputs.
- ✅ **Mask sensitive data like names and contact information in the input before processing.**

---

### Question 40

A Generative AI Engineer is tasked with creating a multilingual chatbot for e-commerce. What factor should they prioritize when selecting an LLM?

- Model size.
- Latency.
- ✅ **Multilingual performance benchmarks.**
- Token length support.

---

### Question 41

A Generative AI Engineer is designing a system to generate meeting summaries. Each summary should include participants, key decisions, and next steps. What prompt structure is most effective? (Choose two)

- Use a high-temperature setting to generate creative responses.
- Use a generic prompt like "Summarize the meeting."
- Focus on condensing the text into fewer words.
- ✅ **Specify fields in the prompt: Provide a summary with participants, key decisions, and next steps.**
- ✅ **Add an example: Participants: Alice, Bob; Decisions: Approve budget; Next Steps: Schedule follow-up.**

---

### Question 42

A Generative AI Engineer is tasked with designing a multi-agent system to automate customer queries about order statuses, delivery times, and refunds. Which tools are required to expose agent functions effectively?

- Use a summarization model to condense customer queries.
- Apply embeddings to represent order details semantically.
- ✅ **Build a prompt template that specifies agent capabilities and provides examples for each function.**
- Train a rule-based system to handle each type of query.

---

### Question 43

What is the primary benefit of registering a model’s signature when deploying an endpoint?

- It increases model training efficiency.
- It enables real-time logging of model performance.
- ✅ **It ensures that the model receives inputs and returns outputs in the correct format.**
- It reduces latency during inference.

---

### Question 44

A Generative AI Engineer must deploy a multi-user RAG application that analyzes scientific research articles. The application should support concurrent queries while protecting sensitive data. What measures should they implement? (Choose two)

- ✅ **Use role-based access control (RBAC) to manage user permissions.**
- Skip concurrency testing and deploy with default settings.
- Use shared access keys for user authentication.
- ✅ **Encrypt data at rest and in transit to protect sensitive content.**
- Use public vector stores to simplify deployment.

---

### Question 45

A Generative AI Engineer is creating a chain in LangChain to answer customer questions about technical manuals. The system should handle lengthy manuals with a 4,096-token limit. How should the engineer structure the chain?

- Skip retrievers and directly query the entire document.
- ✅ **Use chunking to divide manuals into manageable sections, a retriever to fetch relevant chunks, and an LLM to generate answers.**
- Process entire manuals without chunking.
- Summarize manuals into short paragraphs before querying.