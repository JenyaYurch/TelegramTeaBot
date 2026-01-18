# Test #1: Questions and Answers

### Question 1 (Application Development)

A Generative AI Engineer is creating an agent-based LLM system for their favorite monster truck team...

- Instruct the LLM to respond with “RAG,” “API,” or “TABLE”...
    
    Explanation: Incorrect — lacks scalability and agent design fit.
    
- Build a system prompt with all possible event dates and table information...
    
    Explanation: Incorrect — reduces efficiency and scalability.
    
- Ingest PDF documents ... vector store and query via RAG.
    
    Explanation: Incorrect — only handles text, not API or tables.
    
- ✅ Correct: Write a system prompt for the agent listing available tools and bundle it into an agent system that runs a number of calls to solve a query.
    
    Explanation: Correct — tools enable handling diverse query types.
    

---

### Question 2 (Application Development)

Fraud detection system with experiments, metrics, and easy deployment.

- TensorFlow built-in logging and deployment.
    
    Explanation: Incorrect.
    
- Cloud document management for tracking.
    
    Explanation: Incorrect.
    
- Spreadsheet manual tracking.
    
    Explanation: Incorrect.
    
- ✅ Correct: Use MLflow to log experiments, track metrics, and streamline deployment.
- Custom Python logs + Flask deploy.
    
    Explanation: Incorrect.
    

---

### Question 3 (Data Preparation)

PDFs with text and images; least code to extract text.

- flask — Incorrect.
- beautifulsoup — Incorrect.
- numpy — Incorrect.
- ✅ Correct: unstructured — designed for PDFs with minimal code.

---

### Question 4 (Application Development)

Evaluate model for summarizing academic papers. Choose two.

- Evaluate token usage — Incorrect.
- ✅ Correct: Human evaluation for domain correctness.
- Measure perplexity — Incorrect.
- ✅ Correct: ROUGE for overlap + domain-specific metrics for semantic accuracy.
- BLEU — Incorrect.

---

### Question 5 (Assembling and Deploying Applications)

Up-to-date news + stock prices architecture.

- ✅ Correct: Agent with tools for SQL over Delta and web search; feed retrieved values to LLM.
- Use LLM to summarize news and look up tickers — Incorrect.
- Query Delta and have LLM generate search queries — Incorrect.
- Store news and prices in vector store; RAG at runtime — Incorrect.

---

### Question 6 (Application Development)

Preprocess prompts with custom code.

- ✅ Correct: MLflow PyFunc model that preprocesses prompts.
- Better not to preprocess — Incorrect.
- Prefer postprocess only — Incorrect.
- Modify LLM architecture — Incorrect.

---

### Question 7 (Application Development)

Sensitive internal RAG, no third-party transfer, quality prioritized.

- BGE-large — Incorrect.
- OpenAI GPT-4 — Incorrect.
- Dolly 1.5B — Incorrect.
- ✅ Correct: Llama2-70B — open-source, on-prem, high quality.

---

### Question 8 (Assembling and Deploying Applications)

Real-time sports commentary source of truth.

- AutoML — Incorrect.
- ✅ Correct: Feature Serving — enables real-time data access.
- DatabricksIQ — Incorrect.
- Foundation Model APIs — Incorrect for real-time data ingress.

---

### Question 9 (Assembling and Deploying Applications)

Best assistant for multi-language code generation, quality first.

- Llama2-70b — Incorrect.
- ✅ Correct: CodeLlama-34B.
- MPT-7b — Incorrect.
- BGE-large — Incorrect.

---

### Question 10 (Application Development)

Low cost QA for frequently updated docs.

- Prompt + agent + fine-tuned LLM — Incorrect.
- ✅ Correct: Prompt + retriever + LLM; insert retrieved context into prompt.
- Prompt engineering + LLM only — Incorrect.
- Frequent fine-tuning — Incorrect.

---

### Question 11 (Application Development)

External chatbot routes to appropriate models.

- ✅ Correct: Multi-step workflow: identify intent then route to text-to-SQL or payment.
- Only prior events — Incorrect.
- Only process payments — Incorrect.
- Two separate chatbots — Incorrect.

---

### Question 12 (Assembling and Deploying Applications)

Easiest Databricks deployment.

- ✅ Correct: Log with MLflow, register to Unity Catalog, start serving endpoint.
- Flask/Gunicorn — Incorrect.
- Pickle + Volume — Incorrect.
- Local save + Docker — Incorrect.

---

### Question 13 (Assembling and Deploying Applications)

Pass secrets to PyFunc endpoint.

- spark.conf.set() — Incorrect.
- Plain text — Incorrect.
- ✅ Correct: Environment variables.
- Feature Store API — Incorrect.

---

### Question 14 (Governance)

Test dev with realistic prod Delta data.

- Point dev to prod directly — Incorrect.
- Copy entire table unchanged — Incorrect.
- Synthetic dataset — Incorrect.
- ✅ Correct: Unity Catalog masked dev view with access controls.

---

### Question 15 (Application Development)

What will NOT improve poem-like style.

- Few-shot examples — Incorrect to mark; they DO help.
- Fine-tune on desired style — Incorrect to mark; helps.
- Explicit style prompt — Incorrect to mark; helps.
- ✅ Correct: Use a neutralizer to normalize source tone — does not fix output style.

---

### Question 16 (Governance)

What will NOT help ensure financial-news relevance.

- ✅ Correct: Profanity filter — language safety, not relevance.
- Manual reviews — Incorrect to mark; they help relevance.
- Increase compute for speed — Incorrect to mark; not direct relevance but not the key.
- Finance-tailored content filters — Incorrect to mark; they help.

---

### Question 17 (Assembling and Deploying Applications)

Cost-conscious cancer-research RAG quality.

- Limit queries/day — Incorrect.
- Largest LLM — Incorrect.
- ✅ Correct: Smaller domain-specific LLM.
- Limit relevant docs — Incorrect.

---

### Question 18 (Data Preparation)

Extract content from HTML manuals with nested tables. Choose two.

- pytesseract — Incorrect.
- ✅ Correct: LXML.
- ✅ Correct: BeautifulSoup.
- pdfplumber — Incorrect.
- PyPDF2 — Incorrect.

---

### Question 19 (Application Development)

HR PDFs QA system high-level tasks.

- Interaction matrix + ALS — Incorrect.
- ✅ Correct: Chunk + embed to vector store → retrieve → generate with LLM.
- Summarize docs + large window — Incorrect.
- Averaged doc embeddings + pick best doc — Incorrect.

---

### Question 20 (Evaluation and Monitoring)

Metric to evaluate summaries of technical research articles.

- BLEU — Incorrect.
- Word Count — Incorrect.
- Latency — Incorrect.
- ✅ Correct: ROUGE.

---

### Question 21 (Governance)

Safeguard birthday poem app from malicious inputs.

- ✅ Correct: Safety filter to detect harmful inputs and refuse.
- Reduce interaction time — Incorrect.
- More compute — Incorrect.
- Remind then continue — Incorrect.

---

### Question 22 (Data Preparation)

Evaluate prompt-response pairs for alignment. Choose two.

- Random sampling — Incorrect.
- Token usage efficiency — Incorrect for alignment.
- ✅ Correct: Prompt relevance to the query.
- ✅ Correct: Response completeness.
- Prompt verbosity — Incorrect.

---

### Question 23 (Governance)

Patient reports severe headaches and dizziness for 2 days.

- Provide articles — Incorrect.
- Casual empathy — Incorrect.
- ✅ Correct: Direct to local emergency services.
- Ask for more details — Incorrect given urgency.

---

### Question 24 (Data Preparation)

Chunking long legal texts.

- Single chunk — Incorrect.
- Equal-sized chunks ignoring structure — Incorrect.
- ✅ Correct: Logical sections under token limits.
- 30% overlap — Incorrect.

---

### Question 25 (Assembling and Deploying Applications)

RAG for technical regulations — sequence to deploy.

- Ingest → Index → Evaluate → Deploy — Incorrect (omits query and generation sequence).
- User queries before ingest/index — Incorrect.
- ✅ Correct: Ingest → Index → User queries LLM → Retrieve → Generate → Evaluate → Deploy.
- Evaluate after generation but before deploy — Incorrect order.

---

### Question 26 (Application Development)

Library for multi-step LLM workflow.

- ✅ Correct: LangChain.
- Pandas — Incorrect.
- TensorFlow — Incorrect.
- PySpark — Incorrect.

---

### Question 27 (Evaluation and Monitoring)

Engagement metric for gaming chatbot.

- Randomness — Incorrect.
- Lack of relevance — Incorrect.
- Repetition — Incorrect.
- ✅ Correct: Diversity of responses.

---

### Question 28 (Data Preparation)

Incomplete responses in support-ticket RAG. Choose two.

- ✅ Correct: Decrease chunk size.
- Increase chunk size — Incorrect.
- Larger embedding model — Incorrect for this issue directly.
- ✅ Correct: Add segment labels to chunks.
- Limit number of retrieved chunks — Incorrect.

---

### Question 29 (Data Preparation)

Store chunks for Vector Search.

- JSON files in Volume — Incorrect.
- Unique doc id then save — Incorrect.
- Train/test split then save — Incorrect.
- ✅ Correct: Flatten to one chunk per row, unique row id, save to Delta.

---

### Question 30 (Design Applications)

Summaries include how-they-were-generated explanations.

- Revisit ingestion — Incorrect.
- Tune chunk size / embeddings — Incorrect.
- ✅ Correct: Provide few-shot examples of desired output format.
- Truncate by splitting newlines — Incorrect.

---

### Question 31 (Application Development)

Open-source LLM with large context window.

- DistilBERT — Incorrect.
- ✅ Correct: MPT-30B.
- Llama2-70B — Incorrect for larger context window need.
- DBRX — Incorrect option.

---

### Question 32 (Application Development)

Augment inputs for meal-plan chatbot. Choose two.

- ✅ Correct: Add context like portion sizes and preferences.
- Summarize inputs — Incorrect.
- ✅ Correct: Add examples of similar meal plans.
- Rule-based fixed plans — Incorrect.
- Classification only — Incorrect.

---

### Question 33 (Assembling and Deploying Applications)

After create_endpoint for Vector Search with managed embeddings, call next:

- similarity_search() — Incorrect (needs index first).
- get_index() — Incorrect (none exists yet).
- ✅ Correct: vsc.create_delta_sync_index().
- create_direct_access_index() — Incorrect for managed embeddings default.

---

### Question 34 (Evaluation and Monitoring)

Metric to assess translation accuracy.

- ✅ Correct: BLEU.
- Cosine similarity — Incorrect.
- ROUGE — Incorrect for translation.
- Perplexity — Incorrect.

---

### Question 35 (Assembling and Deploying Applications)

Recommend best-matched team member.

- Keywords over profiles — Incorrect.
- ✅ Correct: Tool for availability + embed team profiles in vector store; retrieve with project scope and filters.
- Embed scopes and retrieve with profiles — Incorrect.
- Per-candidate similarity iteration — Incorrect scalability.

---

### Question 36 (Design Applications)

Prompt to format availability label and JSON.

- Respond “Out of Stock” if customer asks for a product — Incorrect.
- ✅ Correct: Provide transcript, outputs are “In Stock” or “Out of Stock,” require JSON like {"call_id":"123","label":"In Stock"}.
- Inquire availability and return label — Incorrect (no JSON requirement).
- Same as first — Incorrect.

---

### Question 37 (Design Applications)

Tools for legal risk reasoning. Choose two.

- Visualization tool — Incorrect.
- Classification model only — Incorrect.
- Decision tree — Incorrect.
- ✅ Correct: Embedding model for semantic analysis.
- ✅ Correct: Retrieval for precedents/templates.

---

### Question 38 (Assembling and Deploying Applications)

Privacy compliance for customer-support RAG. Choose two.

- ✅ Correct: API key authentication.
- Skip encryption — Incorrect.
- Public vector store — Incorrect.
- Unrestricted access — Incorrect.
- ✅ Correct: Encrypt data at rest and in transit.

---

### Question 39 (Evaluation and Monitoring)

Evaluate internal RAG application.

- ✅ Correct: Curate dataset; test retrieval and generation separately; use MLflow eval metrics.
- Benchmark LLMs only — Incorrect.
- LLM-as-a-judge — Incorrect as sole method.
- Cosine similarity alone — Incorrect for generation quality.

---

### Question 40 (Design Applications)

Prompt to extract JSON from emails (order_id, date, sender_email).

- ✅ Correct: Specify fields and provide an example JSON output.
- Human-readable format — Incorrect.
- JSON without example — Incorrect.
- JSON without example — Incorrect.

---

### Question 41 (Application Development)

Fix LangChain chain error.

- ✅ Correct: Initialize LLMChain with llm=OpenAI() and the PromptTemplate; then generate.
- generate("funny") — Incorrect.
- Pass LLM into PromptTemplate — Incorrect.
- Manually format template then chain — Incorrect approach.

---

### Question 42 (Application Development)

Preprocess user queries for custom LLM.

- Delta Live Table — Incorrect for realtime queries.
- Spark job — Overkill.
- Fine-tune LLM to preprocess — Incorrect.
- ✅ Correct: PyFunc preprocessing model integrated with the app.

---

### Question 43 (Design Applications)

Filter irrelevant content for SnoPen AI.

- Keep all articles — Incorrect.
- Single chunky consolidation — Incorrect.
- ✅ Correct: System prompt constraint to only answer SnoPen AI questions.
- Assume all info is about SnoPen — Incorrect.

---

### Question 44 (Evaluation and Monitoring)

Low request volume vs provisioned throughput.

- Throttle batches — Incorrect for cost.
- Use External Models — Incorrect.
- ✅ Correct: Pay-per-token throughput.
- Smaller model only — Not directly addressing throughput costs.

---

### Question 45 (Design Applications)

Restaurant bookings assistant input/output.

- Reviews → sentiment — Incorrect.
- ✅ Correct: Online chat logs → interactive buttons for booking details.
- Online chat logs → cancellation options — Incorrect focus.
- Group logs by users and summarize — Incorrect.

---

Notes:

- All choices retained; correct answers marked with ✅ Correct as requested.
- Structure follows the example’s Q&A format.