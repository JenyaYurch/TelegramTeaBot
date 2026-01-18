# Test #5: Questions and Answers

Below are the questions with choices. Correct answers are highlighted.

---

### Question 1

A Generative AI Engineer needs to evaluate the performance of a RAG system trained on legal documents. What metrics and tools should be used? (Choose two)

- Latency to measure query processing speed.
- Token usage to track computational costs.
- BLEU scores for evaluating output text similarity.
- ✅ **Recall** to measure how many relevant documents are retrieved.
- ✅ **NDCG (Normalized Discounted Cumulative Gain)** to measure ranking quality.

---

### Question 8

A Generative AI Engineer is tasked with monitoring a production LLM application for a multilingual customer support system. What key metrics should they track? (Choose two)

- ✅ **Latency, response accuracy, and language coverage.**
- Fine-tuning accuracy for each language.
- BLEU scores for multilingual responses.
- ✅ **Token usage and cost per query.**
- Input-output length ratio.

---

### Question 16

A Generative AI Engineer is processing invoices stored as scanned PDFs for a retrieval-based application. The text includes numerical details like invoice IDs, amounts, and dates. Which Python package is the best fit for extracting this content? (Choose two)

- Tika
- ✅ **PyTesseract**
- PyPDF2
- ✅ **Textract**

---

### Question 17

A Generative AI Engineer must preprocess multilingual documents for a RAG system that serves English-only queries. What preprocessing step ensures consistency?

- Process all documents without identifying their language.
- Retain all documents to provide potential multilingual functionality.
- Translate all non-English content into English before further processing.
- ✅ **Detect and filter non-English documents using a language detection tool.**

---

### Question 24

A Generative AI Engineer is developing a chatbot to help an internal HelpDesk find related tickets and resolutions. Which TWO data sources best identify ticket root cause and resolution? (Choose two)

- ✅ **call_detail**
- call_rep_history
- maintenance_schedule
- call_cust_history
- ✅ **transcript Volume**

---

### Question 34

A Generative AI Engineer is controlling LLM costs for a RAG application on Databricks. What strategies should they implement? (Choose two)

- Rely on fine-tuning the largest model for all queries.
- Increase context length for more comprehensive outputs.
- Limit API calls by caching frequently retrieved outputs.
- ✅ **Use smaller LLMs for non-complex queries while reserving larger models for critical tasks.**
- ✅ **Optimize token usage to minimize input-output lengths for each query.**

---

### Question 36

A Generative AI Engineer is developing a multi-stage reasoning pipeline for a customer support chatbot. What is a critical design principle?

- Use rule-based systems for document retrieval.
- ✅ **Ensure tools are interoperable and can share data seamlessly between stages.**
- Focus on generating responses without retrieval.
- Minimize the number of tools to reduce complexity.

---

### Question 39

A Generative AI Engineer must deploy a Vector Search index for a knowledge base of scientific papers with real-time, low-latency queries. What should they use? (Choose three)

- Lightweight CPU infrastructure to reduce costs.
- ✅ **Distributed databases to store raw documents.**
- A summarization model trained on scientific datasets.
- ✅ **High-performance GPUs for low-latency computations.**
- ✅ **FAISS for creating and querying the vector index.**

---

### Question 43

Selecting an LLM for an FAQ retrieval system to balance accuracy, cost efficiency, and scalability. Which criteria should guide the selection? (Choose three)

- Token usage per query for cost tracking.
- Training dataset diversity for better generalization.
- ✅ **Model size and architecture to control computational costs.**
- ✅ **Response perplexity to ensure fluent and natural outputs.**
- ✅ **Latency metrics to ensure real-time responsiveness for user queries.**

---

### Question 44

Deploying an LLM application using Foundation Model APIs for real-time customer support. What considerations are necessary for optimal serving?

- Reduce compute resources to minimize costs.
- Skip API rate limits to allow unrestricted queries.
- Use Foundation Model APIs without monitoring latency or compute resources.
- ✅ **Ensure sufficient compute resources, manage API rate limits, and monitor latency.**

---

### Question 45

A RAG system answers questions about company financial reports, but users say answers are vague and lack citations. How to improve?

- Increase the model temperature to encourage more creative responses.
- ✅ **Add a step in the pipeline to include relevant citations with retrieved content.**
- Use a summarization model to simplify the financial data.
- Fine-tune the model on financial report datasets.

---

### Question 2

A Generative AI Engineer must select a model from a marketplace for generating personalized financial advice. The system must prioritize accuracy and compliance. What attributes of the model should guide the selection? (Choose two)

- Focus on models with larger parameter counts for better performance.
- ✅ **Evaluate the model’s metadata for training domain and fine-tuning details.**
- Choose a model with low latency for real-time responses.
- Select a model with low perplexity to ensure fluency.
- ✅ **Prioritize models with high accuracy on financial datasets.**

---

### Question 3

A Generative AI Engineer is tasked with designing a pipeline to summarize legal documents accurately. How should they evaluate the effectiveness of the summarization model?

- Focus solely on user feedback.
- Use token counts to measure the length of the summaries.
- ✅ **Use metrics such as ROUGE and BLEU scores to measure summarization quality.**
- Measure response latency only.

---

### Question 4

A Generative AI Engineer is tasked with choosing an embedding model for a search engine handling long research papers. What factor is most critical? (Choose two)

- Cost of inference.
- Token diversity.
- ✅ **Context length supported by the embedding model.**
- ✅ **Semantic similarity accuracy.**
- Training dataset size.

---

### Question 5

A Generative AI Engineer must augment prompts dynamically based on user input. The user queries a customer support chatbot about “late delivery.” What is the best way to handle this?

- Rely only on pre-written responses.
- ✅ **Include relevant context such as the order date, ID, and expected delivery time in the prompt.**
- Use a generic prompt like “Explain the issue.”
- Exclude all contextual information to keep the prompt concise.

---

### Question 6

A Generative AI Engineer is asked to deploy a pipeline that retrieves relevant documents and answers user queries. Which component is critical for improving retrieval accuracy?

- A fine-tuned classification model.
- Pre-trained response generation templates.
- Shorter document chunk lengths.
- ✅ **A high-quality embedding model trained on domain-specific data.**

---

### Question 7

A Generative AI Engineer is tasked with training a chatbot to summarize long technical manuals. Many manuals contain redundant examples that inflate the dataset size. What should the engineer prioritize during preprocessing?

- Replace redundant examples with placeholders.
- ✅ **Remove redundant examples while preserving unique, meaningful content.**
- Exclude entire manuals containing redundancy.
- Retain all examples for completeness.

---

### Question 9

A Generative AI Engineer is tasked with masking sensitive user information in a customer support chatbot. What is the most effective approach to achieve this?

- Use a summarization model to exclude sensitive details.
- Rely on the LLM’s training to avoid generating sensitive outputs.
- ✅ **Implement regex-based patterns to identify and mask sensitive data like phone numbers and credit card details.**
- Manually filter user inputs before processing.

---

### Question 10

A Generative AI Engineer must deploy an LLM application that uses Foundation Model APIs. The application needs to handle document summarization and integrate retrieval capabilities. What sequence should they follow to deploy the application effectively?

- Deploy the endpoint first and configure the embedding model later.
- Use pre-trained summarization models without retrieval support.
- ✅ **Configure Foundation Model API access, create embeddings for documents, build a vector store, and deploy the endpoint.**
- Skip embedding creation and rely on document metadata.
- Skip retrieval capabilities and rely solely on the LLM for summarization.

---

### Question 11

What is the primary purpose of guardrails in Generative AI applications?

- ✅ **To ensure outputs are safe, accurate, and aligned with application requirements.**
- To improve response diversity for creative tasks.
- To limit model outputs to a fixed length.
- To reduce latency in model inference.

---

### Question 12

A Generative AI Engineer needs to design a prompt for a document summarization system that highlights key points and outputs summaries in bullet points. What should the prompt include?

- ✅ **Summarize the document in bullet points highlighting the key points.**
- Highlight the main ideas of the document in a concise paragraph.
- Generate a summary of the document.
- Create an abstract of the document for a general overview.

---

### Question 13

A Generative AI Engineer must select a chunking strategy for summarizing government reports with 10,000+ words. What is the best approach?

- Split the document into equal-sized chunks of 1,000 tokens.
- ✅ **Chunk based on sections like "Introduction" and "Findings," ensuring each chunk stays within token limits.**
- Process the entire document as a single chunk.
- Overlap all chunks by 200 tokens.

---

### Question 14

A Generative AI Engineer must deploy a basic RAG application for a customer support system. The application requires embedding models for vector search, retrievers for document lookup, and an LLM for response generation. What are the steps to deploy this application?

- Only configure the retriever and directly connect it to the LLM for responses.
- ✅ **Install dependencies, prepare embedding models, configure retrievers, and deploy an endpoint using model serving.**
- Deploy the LLM first, then configure retrievers and embeddings post-deployment.
- Use an embedding model for storage and retrieval, skipping retrievers entirely.

---

### Question 15

A Generative AI Engineer is creating a pre- and post-processing pipeline for a PyFunc model. Why is this approach useful?

- It reduces the need for retraining the model.
- It automates hyperparameter tuning for the model.
- It minimizes API costs by batching inputs.
- ✅ **It allows data to be transformed before and after model inference, ensuring compatibility and optimized outputs.**

---

### Question 18

A Generative AI Engineer is selecting source documents for training a RAG system that answers healthcare questions. What criteria should guide document selection?

- ✅ **Select documents with high-quality medical information relevant to the target domain.**
- Select documents with diverse but non-specialized medical content.
- Include all publicly available medical texts regardless of relevance.
- Prioritize lengthy documents to maximize training data size.

---

### Question 19

A Generative AI Engineer is building a QA system to assist medical professionals. The system must retrieve answers from medical guidelines and provide explanations. What chain components are required?

- A classification model to categorize queries by topic.
- A rule-based system to map queries to guideline sections.
- A summarization model to condense guideline content.
- ✅ **A retriever to fetch guideline sections and an LLM to generate responses with explanations.**

---

### Question 20

A Generative AI Engineer is creating an LLM-based application where documents for the retriever are chunked to 512 tokens each. The engineer prioritizes cost and latency over quality. Which configuration fulfills their need?

- ✅ **Context length 512; smallest model is 0.13GB and embedding dimension 384.**
- Context length 2048; smallest model is 11GB and embedding dimension 2560.
- Context length 32768; smallest model is 14GB and embedding dimension 4096.
- Context length 514; smallest model is 0.44GB and embedding dimension 768.

---

### Question 21

A Generative AI Engineer is tasked with selecting a chunking strategy for legal documents to optimize retrieval in a RAG system. The documents include lengthy paragraphs and footnotes. What strategy should they adopt?

- ✅ **Divide the document into logical sections based on paragraphs, ensuring chunks remain within token limits.**
- Process the entire document as a single chunk.
- Split the document into equal-sized chunks without considering content structure.
- Overlap all chunks by 200 tokens.

---

### Question 22

A Generative AI Engineer is tasked with selecting an embedding model for a recommendation system. The system must process product descriptions and customer reviews. What factors are most critical for selecting the embedding model?

- Tokenization efficiency to reduce computational costs.
- Compatibility with pre-trained LLMs.
- ✅ **Context length and semantic understanding of product descriptions and reviews.**
- Availability of public pre-trained embeddings.

---

### Question 23

A Generative AI Engineer must select an embedding model for FAQ retrieval. The system must support fast lookups and high accuracy. What strategy ensures optimal performance? (Choose two)

- Use a generative model for response generation instead of embeddings.
- ✅ **Choose an embedding model with high accuracy on semantic similarity benchmarks.**
- ✅ **Use approximate nearest neighbor (ANN) search for faster lookups.**
- Use a small embedding model to save costs.
- Prioritize token length over speed.

---

### Question 25

A Generative AI Engineer must evaluate a new LLM for summarizing research papers. The evaluation should prioritize accuracy and informativeness. What metrics and tools are most appropriate? (Choose two)

- Latency to measure the model’s response speed.
- ✅ **Human qualitative assessment for relevance and informativeness.**
- Token usage to evaluate computational cost.
- ✅ **ROUGE for measuring content overlap between generated summaries and reference summaries.**
- Perplexity for evaluating the fluency of summaries.

---

### Question 26

A Generative AI Engineer is deploying a model that requires both embeddings and an LLM for document summarization. The model must handle high throughput for real-time queries. What infrastructure should they prioritize?

- Skip embedding storage and rely only on the LLM for summarization.
- Use a local server with CPU-only resources to save costs.
- ✅ **Deploy on a distributed cloud infrastructure with GPU acceleration for model inference and storage optimization for embeddings.**
- Deploy the model on a single cloud instance with minimal scaling capabilities.

---

### Question 27

A Generative AI Engineer is tasked with deploying an LLM application that uses a vector store for document retrieval. The application must ensure low latency and scalability. What infrastructure should they prioritize?

- Deploy the application on a single-node server to minimize complexity.
- ✅ **Deploy the application on a scalable cloud infrastructure with a high-performance database for the vector store.**
- Use local storage for vector data to minimize costs.
- Skip using a vector store and rely on direct LLM query processing.

---

### Question 28

A Generative AI Engineer is tasked with selecting a model from a marketplace to perform entity recognition for legal documents. What factors should they prioritize in the model metadata? (Choose two)

- ✅ **Fine-tuning capabilities for legal datasets.**
- Multilingual capabilities.
- The number of training parameters.
- ✅ **Performance on entity recognition benchmarks.**
- Response generation speed.

---

### Question 29

A Generative AI Engineer must deploy a Foundation Model API for a conversational agent. The API usage is expected to grow rapidly. How should the engineer optimize for scalability?

- Use a fixed number of compute resources to handle peak demand.
- Reduce the context length to save computational resources.
- ✅ **Implement horizontal scaling with autoscaling policies to handle variable workloads.**
- Implement rate limits without scaling the infrastructure.

---

### Question 30

A Generative AI Engineer must select chain components for a system that answers user queries about company policies and cites specific policy sections. What components are essential?

- A classification model to categorize user queries by policy topic.
- A summarization model to condense policy documents.
- ✅ **A retriever to fetch relevant policy sections and an LLM to generate responses with citations.**
- A decision tree for guiding users to policy answers.

---

### Question 31

A Generative AI Engineer must preprocess legal contracts before using them in a retrieval system. What step is most critical for improving retrieval accuracy?

- ✅ **Chunk the contracts by logical sections, such as clauses or exhibits, and ensure chunks fit within the model’s token limits.**
- Retain the entire contract as a single document.
- Randomly remove redundant sections.
- Split the contracts into equal-sized chunks.

---

### Question 32

A Generative AI Engineer is tasked with summarizing user reviews for a product. The summary must highlight common themes and sentiment. What is the most suitable model task?

- ✅ **Text summarization**
- Text classification
- Sentiment analysis
- Named entity recognition

---

### Question 33

How can metaprompts help in reducing private data exposure in an LLM application?

- Metaprompts block all numerical outputs.
- ✅ **Metaprompts can instruct the model to avoid including specific types of sensitive information in its outputs.**
- Metaprompts adjust the temperature for less risky responses.
- Metaprompts reduce response length, minimizing information exposure.

---

### Question 35

A Generative AI Engineer is tasked with designing a system that converts long academic papers into concise summaries for students. The system should highlight key arguments and conclusions. What LLM configuration is most effective?

- Increase the model’s temperature to produce more diverse summaries.
- Use a generic LLM without fine-tuning.
- ✅ **Fine-tune a summarization LLM on academic texts to generate concise summaries.**
- Reduce the model’s response length to ensure conciseness.

---

### Question 37

A Generative AI Engineer is designing a conversational AI for customer service. The AI must process queries and recommend actions based on the conversation’s context. What should the engineer prioritize in the prompt design?

- Avoid examples to encourage creativity.
- Specify only the tone of the conversation.
- Focus on brevity to generate concise responses.
- ✅ **Include clear context and desired output. Example: “User is asking about late deliveries. Recommend next steps to resolve their issue.”**

---

### Question 38

A Generative AI Engineer is deploying a pyfunc model that predicts loan approvals. The model requires pre- and post-processing. What steps should the engineer take to ensure usability?

- Use only preprocessing without any post-processing.
- Pass raw inputs directly to the model for faster predictions.
- ✅ **Preprocess inputs (e.g., clean and standardize data), run predictions through the pyfunc model, and format outputs (e.g., "Approved" or "Denied") for user clarity.**
- Skip post-processing and return raw model scores.

---

### Question 40

A Generative AI Engineer must evaluate the success of a summarization pipeline for legal documents. The generated summaries must be concise and include all critical legal points. Which metrics should the engineer prioritize?

- Latency and perplexity to track speed and fluency.
- ✅ **ROUGE and recall to measure content relevance and coverage.**
- Precision and retrieval accuracy to optimize inputs.
- BLEU and response length to measure accuracy and conciseness.

---

### Question 41

A Generative AI Engineer is working on a chatbot that summarizes customer queries for a support team. The chatbot occasionally leaks sensitive data in summaries. What guardrail technique is most effective?

- ✅ **Use postprocessing filters to detect and redact sensitive information from generated outputs.**
- Rely on the chatbot’s training to avoid sensitive data leakage.
- Manually review all summaries for sensitive data before sharing.
- Reduce the model’s temperature to limit variability in summaries.

---

### Question 42

A Generative AI Engineer must handle biased data in a RAG application that delivers hiring recommendations. What is the best approach to address bias in the dataset?

- ✅ **Analyze the dataset for potential biases and remove or reweight biased entries to ensure fairness.**
- Reduce the dataset size to exclude potentially biased information.
- Use only pre-trained models and avoid modifying the dataset.
- Ignore the bias, as the model generates outputs based on user queries.