# Untitled

Below are the questions with choices. Correct answers are highlighted.

---

### Question 1

A Generative AI Engineer is designing a chain using LangChain to answer user questions about technical specifications of electronic devices. The chain must handle multi-turn conversations and fetch detailed responses. What elements should the chain include? (Choose two)

- A rule-based system to provide fixed answers for repetitive queries.
- ✅ **A prompt template that maintains conversation history for context.**
- A sentiment analysis model to detect user satisfaction.
- A summarization model to shorten long responses.
- ✅ **A retriever to fetch device specifications from a vector store.**

---

### Question 2

A Generative AI Engineer is building a system for summarizing research papers. The papers often contain complex diagrams and tables. What should they prioritize when designing prompts?

- Include diagrams and tables directly in the prompt.
- Convert diagrams to text descriptions for summarization.
- Prioritize summarizing only abstract sections.
- ✅ **Emphasize summarizing text content only while ignoring diagrams and tables.**

---

### Question 3

Why is it essential to evaluate an LLM's context length when integrating it into a document summarization pipeline?

- To ensure shorter summaries.
- To improve model training efficiency.
- To reduce token usage and inference cost.
- ✅ **To ensure the model can process input documents without truncation, preserving key information.**

---

### Question 4

A Generative AI Engineer must create a pipeline to retrieve and summarize customer reviews. Some reviews contain offensive language. How should they handle preprocessing?

- Retain offensive language for context.
- Summarize without filtering.
- Exclude all reviews containing more than 10 words.
- ✅ **Implement filtering to detect and remove offensive language before summarization.**

---

### Question 5

A Generative AI Engineer is building a pipeline to deploy an LLM that generates personalized travel itineraries. The model needs to handle location data, user preferences, and budget constraints. What key components should the pipeline include?

- ✅ **An embedding model for location and user preference representation, a retriever for querying data, and an LLM for generating itineraries.**
- A rule-based system for fixed travel recommendations.
- A summarization model to condense travel options.
- A classification model to categorize user preferences.

---

### Question 6

A large e-commerce platform needs a product recommendation engine that generates personalized suggestions using user purchase histories. Which pipeline design best fits this use case?

- Use rule-based filters for predefined product categories.
- ✅ **Use embeddings for purchase history and generate recommendations based on similarity scores.**
- Implement a purely generative approach without historical data.
- Generate recommendations based on randomly sampled products.

---

### Question 7

A Generative AI Engineer is selecting an LLM for a RAG application. The application retrieves long documents, and the model must summarize key sections accurately. What factors should guide the LLM choice?

- ✅ **Context length, summarization quality, and inference speed.**
- Model size and training dataset diversity.
- Token limit and BLEU scores.
- Retrieval precision and recall.

---

### Question 8

A Generative AI Engineer is tasked with building a guardrail for an LLM used in customer feedback analysis. The system must block responses containing offensive language. What implementation is most effective?

- Reduce the model’s temperature to minimize random outputs.
- Fine-tune the LLM on a dataset with neutral language.
- ✅ **Integrate content filtering to detect and block offensive language in outputs.**
- Train a classifier to flag offensive responses after generation.

---

### Question 9

A Generative AI Engineer is building a multi-stage reasoning system to assist users in legal contract reviews. The system should identify potential issues, propose revisions, and highlight key clauses. What tools are essential? (Choose two)

- ✅ **An embedding model to semantically analyze contract clauses.**
- ✅ **A retriever to fetch relevant legal references and precedents.**
- A classification model to label clauses by type.
- A summarization model to condense contract text.
- A visualization tool to display highlighted clauses.

---

### Question 10

A Generative AI Engineer must register an LLM in Unity Catalog using MLflow for better governance and reproducibility. What steps should they follow to register the model?

- ✅ **Log the trained model to MLflow, add the model signature, and register it in Unity Catalog for centralized management.**
- Define the input-output formats in Unity Catalog first, then register the model in MLflow.
- Train the model and directly upload it to Unity Catalog.
- Fine-tune the model in Unity Catalog before deployment.

---

### Question 11

A Generative AI Engineer is tasked with designing an assistant for a financial services company. The assistant must recommend personalized savings plans based on user income, expenses, and goals. What should the prompt include? (Choose two)

- Avoid specifying goals to encourage flexibility.
- Use a generic prompt like "Generate a savings plan."
- ✅ **Specify input details like income, expenses, and goals, and request an actionable recommendation.**
- ✅ **Provide an example of a successful savings plan.**

---

### Question 12

A Generative AI Engineer needs to extract text from scanned invoices in JPG format for a financial application. Which Python package is best suited for this task?

- BeautifulSoup for parsing text.
- PyPDF2 for extracting text from images.
- pdfplumber to parse the images.
- ✅ **Tesseract OCR via the pytesseract package.**

---

### Question 13

A Generative AI Engineer is tasked with designing an AI pipeline for translating unstructured user feedback into actionable tasks. The pipeline must highlight priorities and deadlines from the feedback. What is the best approach?

- Use a summarization model to condense feedback.
- Use a rule-based system to extract keywords.
- Use a classification model to categorize feedback.
- ✅ **Use an LLM to analyze user feedback and generate structured outputs with priorities and deadlines.**

---

### Question 14

A Generative AI Engineer must create a LangChain chain for generating personalized responses to user queries. The chain must include context from a vector store and generate coherent answers. What components should the chain include? (Choose two)

- A rule-based system to hardcode responses.
- A summarization model for condensing user inputs.
- A classification model to label user intents.
- ✅ **A retriever for fetching relevant context from the vector store.**
- ✅ **A prompt template to structure user queries for the LLM.**

---

### Question 15

A Generative AI Engineer must prevent hallucinations in an LLM's responses to medical queries. What is the most effective technique?

- ✅ **Ground the LLM’s responses using a retrieval-augmented generation (RAG) pipeline connected to verified medical sources.**
- Use shorter prompts to limit response complexity.
- Train the model on diverse datasets.
- Lower the temperature setting during inference.

---

### Question 16

A Generative AI Engineer is developing a RAG application to answer questions about financial regulations. The retrieved content often contains irrelevant sections. What approach can improve the retrieval process?

- ✅ **Implement an embedding model fine-tuned on financial text to improve semantic relevance.**
- Rely on a rule-based filtering system.
- Increase the retrieval batch size to include more documents.
- Use a summarization model to reduce irrelevant content.

---

### Question 17

A Generative AI Engineer must implement guardrails to prevent a generative model from leaking sensitive data in its responses. What is the most effective strategy?

- Use post-processing filters to remove sensitive information.
- Lower the model temperature to reduce randomness.
- Apply a summarization model to shorten responses.
- ✅ **Use metaprompts to explicitly instruct the model not to include sensitive data.**

---

### Question 18

A Generative AI Engineer is monitoring a deployed RAG system that shows a decline in user satisfaction due to irrelevant outputs. The retrieval system has high latency. What metrics should the engineer focus on to diagnose and resolve the issue?

- Perplexity and BLEU to evaluate output fluency and accuracy.
- ✅ **Precision, recall, and retrieval latency to measure relevance and identify bottlenecks.**
- User query frequency to identify demand patterns.
- Token usage and response length to optimize costs.

---

### Question 19

A Generative AI Engineer is tasked with building a pipeline for retrieving technical documents and answering user queries. Which strategy best ensures accurate responses?

- Focus on using the smallest LLM available.
- Use only pre-trained embeddings for document matching.
- Rely on generic prompts that do not include document-specific details.
- ✅ **Combine document retrieval with context-based prompt augmentation to include relevant details in user queries.**

---

### Question 20

A Generative AI Engineer must evaluate the retrieval performance of a chatbot. The system retrieves many irrelevant documents but also misses some relevant ones. Which metrics should they focus on? (Choose four)

- Sentiment Analysis
- ✅ **Cosine Similarity**
- ✅ **Precision**
- ✅ **F1 Score**
- ✅ **Recall**

---

### Question 21

A Generative AI Engineer is integrating a third-party dataset into a RAG application. Some documents in the dataset are flagged for containing harmful misinformation. What mitigation strategy should they use?

- Use the flagged documents but add disclaimers to outputs.
- Allow flagged documents but train the model to ignore them.
- ✅ **Exclude flagged documents during preprocessing to prevent misinformation from entering the application.**
- Retain flagged documents but monitor their impact during inference.

---

### Question 22

A Generative AI Engineer needs to implement a safety guardrail for a chatbot that handles medical inquiries. The chatbot must avoid giving medical advice but still provide relevant information. What guardrail technique is most appropriate?

- ✅ **Use metaprompts instructing the chatbot to defer medical advice and only provide general information.**
- Reduce the model temperature to limit randomness.
- Train the LLM on a dataset with neutral language.
- Apply a classifier to flag risky outputs post-generation.

---

### Question 23

A Generative AI Engineer is evaluating the performance of a RAG application using MLflow. What metrics should they track to assess retrieval effectiveness?

- BLEU and ROUGE scores for evaluating text generation.
- Model perplexity during training.
- Token usage per query.
- ✅ **Precision, recall, and NDCG (Normalized Discounted Cumulative Gain).**

---

### Question 24

A Generative AI Engineer is designing a prompt for generating JSON-based responses from user queries about inventory details. Each response should include fields for item name, stock level, and location. Which prompt will achieve this?

- ✅ **Generate a JSON response including item_name, stock_level, and location based on the query.**
- Provide information about the inventory.
- Include details about the stock, but do not enforce a format.
- Summarize the inventory details based on the query.

---

### Question 25

A Generative AI Engineer is developing a chatbot designed to assist users with insurance-related queries. To comply with company policy, the chatbot must avoid responding to political inquiries and instead provide a standard message: “Sorry, I cannot answer that. I am a chatbot that can only answer questions around insurance.” Which framework type should be implemented to solve this?

- Contextual Guardrail
- Security Guardrail
- Compliance Guardrail
- ✅ **Safety Guardrail**

---

### Question 26

A Generative AI Engineer must design a pipeline for generating personalized travel itineraries. The system must incorporate budget constraints, user preferences, and destination details. What components are critical? (Choose two)

- Use a rule-based system to match users with predefined itineraries.
- ✅ **Use an LLM to generate detailed itineraries dynamically.**
- Use a classification model to categorize destinations by type.
- ✅ **Use an embedding model to represent destinations and preferences semantically.**
- Use a summarization model to condense user inputs into key points.

---

### Question 27

A Generative AI Engineer must deploy a secure endpoint for a RAG application. The endpoint handles sensitive legal documents and must be compliant with data privacy regulations. What measures are essential? (Choose two)

- Use public-facing endpoints without encryption to simplify access.
- ✅ **Implement API key-based authentication for endpoint access.**
- Skip authentication to allow unrestricted access.
- ✅ **Encrypt data at rest and in transit to protect sensitive information.**
- Rely on a shared access key for all users.

---

### Question 28

A Generative AI Engineer is selecting a model for generating summaries of financial reports. The reports often contain tables with numerical data. What should they prioritize?

- ✅ **Choose a model optimized for numerical reasoning and summarization tasks.**
- Focus on the model with the largest context length.
- Select the cheapest available model.
- Use a generative model trained on open-domain text.

---

### Question 29

A Generative AI Engineer is building a conversational agent for a banking application. The agent must handle sensitive information securely. What is the best approach to ensure data security?

- ✅ **Implement encryption for sensitive data and use LLM guardrails to avoid leakage.**
- Train the LLM on datasets with anonymized data.
- Lower the temperature to limit variability in responses.
- Use summarization models to reduce data volume.

---

### Question 30

Which temperature value setting encourages a large language model to generate creative and varied responses?

- Set the temperature to exactly 0.5.
- Disable temperature controls for unconstrained outputs.
- Lower the temperature to a value close to 0.
- ✅ **Increase the temperature to a higher value, like 1.0 or above.**

---

### Question 31

A Generative AI Engineer must implement masking techniques to handle personally identifiable information (PII) in a customer feedback system. What is the primary advantage of this approach?

- Masking reduces the response time for processing user data.
- Masking encrypts the dataset to protect it during storage.
- ✅ **Masking anonymizes sensitive data, reducing privacy risks while preserving analytical value for feedback processing.**
- Masking prevents model overfitting during training.

---

### Question 32

A Generative AI Engineer must clean a dataset of news articles for a RAG system. The articles include unrelated advertisements and redundant metadata. What preprocessing step is necessary?

- ✅ **Remove advertisements and metadata to retain only the main article content.**
- Merge all articles into a single file for consistency.
- Summarize each article into a shorter format.
- Retain all parts of the dataset to preserve the original structure.

---

### Question 33

A Generative AI Engineer must evaluate the safety of responses generated by a medical chatbot. What qualitative metric is most critical?

- Response speed to improve user experience.
- ✅ **Factual accuracy to ensure medically correct responses.**
- Stylistic tone for better engagement.
- Length of the response for user readability.

---

### Question 34

A Generative AI Engineer is tasked with querying a large vector database for a knowledge management system. How should they optimize the query process for performance and accuracy?

- Perform brute-force search for maximum precision.
- Skip embedding optimization and rely on raw text retrieval.
- Reduce query complexity by using smaller embedding models.
- ✅ **Use nearest-neighbor search algorithms with appropriate distance metrics for accurate retrieval.**

---

### Question 35

A Generative AI Engineer must identify resources required to serve features for a RAG application deployed at scale. What resources are critical? (Choose two)

- Batch processing tools for low-latency responses.
- Additional LLM fine-tuning capabilities.
- Tokenization optimization tools.
- ✅ **Sufficient compute power for embeddings and retrieval, storage for vector data, and monitoring tools for performance.**
- ✅ **High-speed internet connections to minimize latency.**

---

### Question 36

A Generative AI Engineer must clean a dataset of scanned financial documents containing extraneous information like watermarks and logos. What preprocessing step is most effective?

- Remove sections with missing text.
- Retain all data to preserve document authenticity.
- Apply a summarization model to condense extracted content.
- ✅ **Use image preprocessing techniques to filter out watermarks and logos before text extraction.**

---

### Question 37

A Generative AI Engineer must build a pipeline that converts unstructured legal documents into structured summaries. The summaries should highlight key clauses, risks, and obligations. Which tools should be included in the pipeline?

- ✅ **An LLM fine-tuned on legal text for generating structured summaries.**
- A retrieval system for fetching similar legal cases.
- A rule-based system for extracting clauses.
- A summarization model trained on general text.

---

### Question 38

A Generative AI Engineer needs to serve a Retrieval-Augmented Generation (RAG) application that uses a foundation model API. What is the key consideration for cost optimization?

- Enable real-time query logging for monitoring.
- ✅ **Batch multiple user queries during inference to reduce API calls.**
- Use a larger model to improve accuracy.
- Remove retrievers to simplify the pipeline.

---

### Question 39

After changing the response-generating LLM in a RAG pipeline from GPT-4 to a model with a shorter context length that the company self-hosts, the engineer is getting an error that the prompt token count exceeds the model’s limit. What TWO solutions should be implemented without changing the response-generating model? (Choose two.)

- ✅ **Decrease the chunk size of embedded documents.**
- Use a smaller embedding model to generate embeddings.
- Reduce the maximum output tokens of the new model.
- ✅ **Reduce the number of records retrieved from the vector database.**
- Retrain the response-generating model using ALiBi.

---

### Question 40

A Generative AI Engineer must register a deployed model to Unity Catalog using MLflow. What is the correct workflow?

- Log the model to MLflow but skip registering it to Unity Catalog.
- Skip configuring metadata during registration.
- Deploy the model directly to Unity Catalog without logging it to MLflow.
- ✅ **Train the model, log it to MLflow, configure metadata, and register it to Unity Catalog.**

---

### Question 41

A Generative AI Engineer just deployed an LLM application at a digital marketing company that assists with answering customer service inquiries. Which metric should they monitor to evaluate the application’s production performance?

- Energy usage per query.
- Final perplexity scores for the training of the model.
- HuggingFace Leaderboard values for the base LLM.
- ✅ **Number of customer inquiries processed per unit of time.**

---

### Question 42

A team is building a RAG system for answering technical queries. Despite having a robust retriever, the system’s responses lack specificity. How can they improve the quality of answers?

- Fine-tune the retriever for classification tasks.
- Increase the size of the retriever index.
- ✅ **Augment the retriever with a context-aware summarizer to provide more precise and relevant answers.**
- Use a smaller LLM to focus on brevity.

---

### Question 43

A Generative AI Engineer must implement guardrails for a chatbot handling legal inquiries to prevent generating inaccurate legal advice. What technique is most effective? (Choose two)

- ✅ **Use metaprompts to instruct the chatbot to limit responses to general information, avoiding legal advice.**
- Train the chatbot on legal datasets to improve accuracy.
- ✅ **Add a disclaimer in all chatbot outputs clarifying its limitations.**
- Block user queries containing legal terms.
- Lower the model temperature to limit output variability.

---

### Question 44

A Generative AI Engineer is tasked with filtering irrelevant sections from product manuals used in a RAG system. The manuals include marketing descriptions, disclaimers, and technical specifications. Which sections should be retained?

- Remove all sections and rely solely on pre-trained model knowledge.
- ✅ **Retain only the technical specifications relevant to user queries.**
- Retain all sections for completeness.
- Include disclaimers and technical specifications.

---

### Question 45

A Generative AI Engineer must prioritize high-quality source documents for training a financial RAG system. Which sources should they focus on?

- ✅ **Regulatory filings and official financial reports.**
- User-submitted financial forum posts.
- User-written financial blogs.
- News articles summarizing financial events.