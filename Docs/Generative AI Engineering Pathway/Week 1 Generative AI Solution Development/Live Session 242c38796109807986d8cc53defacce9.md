# Live Session

Summary

### Meeting Overview

This technical session covered building AI applications using Databricks, with a specific focus on Retrieval Augmented Generation (RAG) applications. There was some initial confusion about whether this was the first or second session in a series, but the instructor proceeded with covering solution development concepts, particularly around document processing and RAG implementation.

### RAG Application Development Process

- **PDF Processing Pipeline**: The demonstration showed converting PDFs to text, breaking text into chunks (~250 words per chunk), and creating vector embeddings
- **Vector Search Implementation**: Creating a vector search index (1024-dimensional embeddings) to enable efficient similarity searching
- **Retrieval Process Flow**:
    1. Question gets embedded using same model as documents
    2. Similarity search finds quantitatively similar chunks (using cosine similarity)
    3. Re-ranking provides qualitative assessment of relevance
    4. Top chunks are sent to LLM with appropriate prompt template

### Handling Tables in PDFs

- Tables in PDFs present a specific challenge for text extraction pipelines
- **Recommended Approach**: Use specialized models designed to understand document structure
- The instructor mentioned Mistral as a model that can better handle tables and non-text content
- Text extraction from raw documents was described as a "first mile headache" that may require specialized solutions
- Current simple extraction methods don't properly maintain table structure

### Framework and Model Considerations

- **LangChain**: Used for chaining components (retrievers, LLMs, etc.) into coherent applications
- **MLflow**: Provides tracing and experiment tracking, important for debugging complex chains
- **Embedding Models**: Specialized for converting text to vector representations (different from generative models)
- **Data Preparation**: Clean data before embedding to maximize token efficiency
    - Remove HTML tags when processing web content
    - Consider text summarization as a pre-embedding step

### Action Items

- [ ]  Explore specialized models for table extraction when working with PDFs containing tabular data
- [ ]  Consider data cleaning strategies before embedding to improve efficiency
- [ ]  Investigate MLflow for tracking experiments when building complex RAG applications

Notes

How to deal with Tables in pdfs? - https://mistral.ai/news/mistral-ocr

https://www.databricks.com/blog/improving-retrieval-and-rag-embedding-model-finetuning

Transcript

It looks like we are at the second.

Uplimit seems to have a problem with my browser sometimes. I'm going to have to log back in because I had this problem before. I guess if I keep too many sessions, give me just a sec. I'll be right back in. Okay.

I'm sorry. You should be able to hear me now, right?

Yeah, okay, beautiful. Sorry about that. All right, so anyway, I'm an Inspector Champion, which means I have all these certs. I'm here through Speedboat, which is an award-winning contractor. I'm also a solution champion. This is a case study of work I did in Australia. I'm also an evangelist for a supply chain analytics company breaking into Databricks.

And here's my QR code for LinkedIn. I've also been a character at Disneyland, and this is me at the Great Soup of Universal Compassion in Australia. I'm an alchemist and a Tibetan doctor, so you can call me Opchi. So, you know, we only have an hour together on the journey of AI app dev. So I'm going to...

Keep going on just going through things as quickly as I can here because we have three major topics. I've run all the slides already. I'm sorry, the two notebooks that we'll be looking at.

The main thing I want to first talk about just briefly is that for those of you who are coming to generative AI as being a data scientist, a lot of times you are not involved in the process. in the entire software development life cycle. So this is a key new world that you're looking at for those of you that are already software developers.

Then you're mostly coming in to understand, you know, the experimentation, trial and error, tweaking types of refinements, also data prep. From the previous class, there's a lot of discussions about chunking strategies and vector embedding strategies that can have big influences on how your corpus performs besides prompt engineering.

I just want to make sure that people understand that it's important to do these types of diagrams. I'm not going to be going through the details of the first. demo and lab for you to be able to play with. I was involved in getting an actual solution that was included in this for the first kind of year of the class that didn't have an actual solution for the first demo.

for the first lab there. So I encourage you not to think about this in terms of the use case that's given in the class. It's a topic for the exercise for the lab, but to think about any apps that you may be looking at so that you understand all the pieces that are necessary. You know, in the big picture, one of the themes that we're.

You know, always looking at is, you know, we're having to build, you know, multiple interactions. And so trying to understand what are the right points to break up. a task to be able to have different LLM interactions, be able to optimize this experience and choosing the best foundation model in most cases for that, right? The foundation model.

Here's the theories of bottles that are available within Databricks, either at pay-per-token or provision throughput that are the easiest. I mean, there's partnerships with... Very easily integrated to be able to try to build this type of work for it. So, um, are, are people not hearing me anymore?

I'm seeing something says no audio.

Okay, so people can hear me. Okay, all right. So, since there's a local problem, thanks for the confirmation. All right, so that's pretty much the core of, you know, what I want to talk about in In preface, before we go into the slides, there's actually just a few slides I'll probably add just to talk about.

You know, when you look at, um, the...

I'll briefly just talk about, you know, making a decision about what you use for a composition framework is a big deal. These are four that the academy team came up with about a year ago, and I will tell you that Matei, the One of the founders of Databricks, who was involved in the Agent Bricks after Spark and MLflow, that kind of stuff. He's thrown a lot of weight around.

That's something we're not going to be doing in demos, but it's really designed around making prompts as an object in code. So to be able to customize what the prompt is based on other item contexts there. So just keep that part going in the back of your mind. When we look at sort of the most common frameworks that people use, lang chain and LAMI index are ones that you want to look at.

Those are things I want to talk about and just in the big picture of when we, you know, there's a there's a transition that we look at, ultimately, where We are trying to go from simple LLM interactions, things like RAG, and just chaining of components between breaking up tasks.

The next thing that we look at is, you know, is really trying to build agents, right? And the three main topics you wanna think about as far as where you're evolving from. from having just the LM interactions that are compound to an agent is having planning, having memory and having tools, right? We're not gonna be seeing a lot of details on planning and memory in the examples.

But these are notes for further research. And also, it's important just to make sure that you're making a good decision on. What type of, you know, budget and what type of investment you're planning to look within the actual agentic tool frameworks, right? So.

Lang chain is not a bad decision as you can see it is an open source piece and it does have a lot of guided work for it and you can also see that there's There's integrations for transforming with hugging faces as well, to look at as far as ones that might lead some of your attention as you get into more advanced topics, right? So just keep that in mind as you're building.

Your applications as making this the baby AGI is a project I don't think has grown much recently. So you probably want to take that one off the list there. So.

Anyway, all right. So with that, I think that, you know, it's not that there's not any good information in the decks. It's that the, you know, as far as core to the big picture, those are the largest pieces of context that I think are. important to review, except for actually just seeing how chaining works.

So let's go ahead and jump right into seeing code for the rest of our time together.

So this notebook is going to take us through several tasks that are part of a typical generative AI app. So we will see those shortly here. Just walk through the code.

All right. So here's an example of a very simple chat application in that we are making a workspace client and then using the chat message. Workspace client is really just so that we have a programmatic authentication into the Databricks workspace that we can use. And

We're using the chat message really as a way of formatting the message, that's the raw JSON here into a structure that can be sent easily into the endpoint to the query, right? This is kind of almost what's in the background of an AI underscore query call or endpoints query actually is.

The same endpoint even if you deploy classical machine learning, right? So but we are adding temperature again temperature is is kind of a level of creativity and and it's You know, that's the positive view of it also is the propensity for hallucination in the language that you have. So if you need to be 100% factual, then.

You want to make sure your temperature is set at zero here, but you sometimes get a drier language when you set it that way.

And so this just gives us a basic interaction of being able to find out about an action movie with Tom Cruise in it. And so it talks about Mission Impossible Fallout as the answer that it returns.

So that's the basic structure of a prompt. Now the next level of abstraction is a simple one, to be able to take a prompt and make a prompt template. We can see here that we're using basic Python syntax for string replacement of variables in generating the template, and then that means that we can pass it in as parameters here.

So, not that far a stretch of imagination to be able to get you back to what we were building dynamically. But again, this is the simplest level. DSPy, like I said, has objects around being able to generate. Prompts is much more complex level. So here we're using a chat Databricks, right? This is a different end point. And if you notice it's part of Lang chain Databricks. This is Lang chain's investment.

in a deeper integration with Databricks here. So it's wrapping some of the same chat message stuff that we had as separate calls earlier. and saying, look, I'm just going to be able to have an end point here and be able to pass it in. passes a stream, a general question, right? So this is essentially without any system prompt that we've added to be able to get this particular answer. And the way it's formatted is a little bit.

Clunky, but it's still usable.

And this is an example of the MLflow trace UI. Again, when you're making decisions on frameworks, certainly make sure that the MLflow... supports the trace UI as the flavor that you're choosing. For JNEI work, these otherwise debug is going to be a lot more difficult.

So, that's an example of a very simple trace. We'll see much more complex ones shortly. Then, a retriever is a type of tool that is integrated with any generic app that's specifically when you're bringing data in from any other source, right? You could argue that what you did in the solution development class with vector search index and the corpus of those PDFs.

is related to the, that's a type of retriever there. Okay, question is MLflow trace and MLflow experiments same or different? The way to describe it is that The MLflow trace is a specific way of being able to instrument a model. If the flavor of the analytic engine, in this case lang chain you're using, supports MLflow trace and MLflow experiment is a way to be able to log.

Artifacts that are part of a model so that they are easily deployable right in the In the fourth class in the series when you talk about deployment and monitoring you'll see scenarios of being being able to build endpoints that are based on MLflow experiments. So, you know, you can have experiments without traces and traces without experiments. In this particular case, we have not logged anything, so this is a trace without an experiment, but it's an excellent question.

Jim Kumar, thank you.

All right, so this is an example of a Lang chain retriever that lets you bring data in from Wikipedia. So you're just basically passing in a string to have it search Wikipedia, and most importantly, save you from all the pain of using Beautiful Soup to have to…

Break up that HTML web page and be able to turn it into text that you can return. So that's a nice little example. Retriever, and then you can see here that there's actually, it has it broken up in three different documents that we're returning. So this is an incantation of those.

Actually, this is just the first document that we're looking at, so there's three more that came in, we just didn't display them.

And, you know, whether we're talking about agents or just LLM apps, function calling is the formal term for some people also call it tools. This is essentially being able to have arbitrary calls to other systems. They may not be returning actual documents like we saw from the Wikipedia retriever or chunks of documents like we saw from the Ragby interaction previous.

demos. But in this case, by giving it a search string, we're going to YouTube and we're getting links for videos, right? So... And again, you see the basic interaction being very simple as far as what we trace and the inputs and outputs clearly defined there.

So the important thing that why this cell is interesting is to show you that there is essentially a system prompt that that's being used internally to the YouTube interaction. And it has arguments similar to the prompt template, right? Because it is. A Lang chain class that you're using, so it makes it a little bit more extensible.

The chain in LangChain is the idea that because it may take multiple interactions to accomplish a task, that you're going to need to make each of those interactions, whether it's a retriever, whether it's a tool, Whether it's an actual chat with an LLM for a formal LLM interaction, and stitch them together very easily into one app. So here's our first example of seeing chaining happen.

It's using a syntactical convention that goes back to the earliest days of Unix. We're making a chain by taking the prompt template, chaining it to the LM Lama, which was that very simple wrapper using the Databricks chat in LangChain Databricks. Manage white space and the text that comes back a little bit more gracefully. So, if we put those all together and invoke a chain, invoking a lang chain,

is the equivalent of doing some type of inference where you have a question coming in, right? So, it's just a slightly different metaphor because, you know, There's not necessarily weights that we're directly working with. It's more of a workflow that is done through the LLM interactions here.

So we're using that same prompt template that we built earlier, passing in the same parameters we've done in test, and then we're seeing this as a better formatted. output, and then we can see that our trace is a little bit more complex. One thing we can see here is, if we look at the execution timeline,

It shows us that, you know, the prompt template did not, you know, out of the 3.67 seconds, 3.6 of it was really in the chat data break. So that round trip between The LLAMA model and what was sent to the string output there. So this gives you a good idea of where you're spending your time.

So here's going back to Shivkumar's question, right? By doing an autolog, turning this on here, what that means is that we will now... be generating a an experiment. And then, and also logging any artifacts that are associated with this, this model, which we'll take a look at.

So, a question, no need to apologize ever for a question, class.

Why we start from week two, second lecture. I thought this was week two. If this is week two, then this is the second module. It looked like that you had started the class last week, so that's why I was starting with this one. Do we need to talk to the solution development? Am I jumping ahead because we didn't do the solution development? Okay.

Yeah, that's okay. Like, I just want to, like I said, looking at the data, sometimes they assign stuff where they don't tell us exactly where we are, but looking at the notes, it looked like this, this series that started. Last week, so there's an earlier session was on the solution development there. So anyway, but you know, like I said, you got access to all of them. It's just that I'm here to talk about this particular one.

Because I think that's the second session in the tier.

If we need to cover solution development instead, I can pivot pretty quickly. We still have enough time to be able to go through. Basics of the other one. It's just going to take me a minute to spin that one up.

Sorry about the confusion there, but like I said, it looked like it had started last week.

Hold on a sec here.

And I'll switch to that over here.

All right, so I apologize for that. Since we're starting from this, you know, from the solution development stuff. I'll back up and first introduce you to the playground. Again, I'm not gonna do a full demo, but when you're trying to make a decision about what is the best element or action, now that you've kind of.

This is the tool here, a playground that you can use, where you can choose any of the built-in Foundation models and be able to do a quick comparison. So, for example, I can put Claude 3-7 Sonnet over here and then compare it to Gemma and then just be able to put in some prompt to see, you know, you know.

And it will basically send the same message to both engines. And so you can see which one kind of matches the information that you like most. That's kind of the nature of the first lab in this scenario here. Let me just, I'm going to.

I'm gonna run the first notebook. Let me see if it, yeah, okay, so it is up here. So let me start, let me switch over to that one. So, when we talk about RAG, as far as the retriever goes, this notebook is starting with a PDF. So we're starting with a raw Databricks volume with a bunch of PDFs. And what we're going to be doing is we're going to be putting them into a Delta table.

And then from the Delta table, we're going to do two things, right? We're going to break it up into chunks of documents using a helper. Large language model. I mean, it's not as big and complex a model as one we can download. And we're going to basically extract the text and make it into chunks.

In the next notebook, we're going to do what's called the word embedding. If you think about if we wanted to embed color, people use red, green, and blue as an 8-bit. If we use 0 to 255 in those three color channels, we can approximate all the colors of the rainbow.

You can think of a vector search index as instead of having three indexes that only have 255 distinct values, you can imagine all being 1024 embeddings in our case, or 100,024 different distinct values of different ranges of floats. So, that's essentially how retrieval augmentation works.

works as being able to have a question come in to be able to find similar documents, which we'll see in the next the next notebook here. So this is basically just showing you, this is just taking that directory and reading the path and being able to create a table from where there's going to be one column that has the PDF documents in it.

This is just going to be an example of seeing what it looks like to return text from that parse. So you can see a sample of the document here. This function here is doing two things. This is one that's in the instruction notes to see the details. This is where it's reading the binary and returning.

And then this is being downloaded from HuggingFace to be able to actually choose a chunk size. This is 500 tokens or approximately 250 words per. per chunk of the document, to be able to go from these 10 documents that we have to being able to generate

We'll see here shortly. Yeah, so 980 chunks come out of those 10 documents. And then here is where we're using a foundation model that does word embedding. This is an example of what a word embedding looks like on just a simple concept of what is Apache Spark. And so there's going to be 124, there are 1024

floats that are generated regardless of whether there's, you know, 50 or 500 tokens in each of the chunks, right? This is the closest map to understanding. The semantic space that's represented mathematically. So, this is essentially taking this embedding

is taking in that chunk, taking it to this embedding algorithm, and then returning this array of floats. And so if we scroll over, we can see this is the content in English for the chunk. And then this is the embedding itself.

And then we write that to a Delta table as our first step in being able to build a retrieval augmentation generation application. Then the next step is where we build a vector search. I think we have enough time. Yeah, we have plenty of time to get this to work.

I think it takes about eight minutes for everything to get completely done through the part, so I'll start talking about the next.

Notebook before we go to the next one. So anyway, so in the binary split before the text extraction, no, the PDF is, the way you can think of it is that first there's a one-to-one mapping. between a PDF and a text extraction, and then the entire text of the PDF is then sent to the

Hugging face, sentence splitter. And so it will look at, it'll parse the data and then decide where in the topic streams things are changing to say, okay, this is one topic. This is one topic.

So, you know, if we, if we went back just to, as a.

So, just to go back to what we're waiting for them to show up. I mean, is the binary split for... No, like I said, the binary is not split for text extraction. The binary itself is read as one for each. There's 10 documents we start with. So 10 different times, the IPDF2 library reads a binary document and returns a text of everything it can parse from that PDF.

And then the 980 chunks that we have are generated from a secondary model, right? So if we go back... It's probably worthwhile to do a couple ad hoc queries on this notebook here. So if we go down to here,

Right, we've essentially created a...

All right. So you can see there's the PDF name. There's content embedding. So the first thing we can do is we can look at PDF name and then account star.

All right, so this shows you that...

So, you know, some of the documents generated 32 chunks. Some of them generated 259 chunks, right? Just depending on the length of the total, you know, the...

We can probably look at some of the length of content, right?

So it makes sense, you know, if you've got 10 times as much content, you're going to have almost 10 times as much chunks, right? So... But the important thing to understand is that regardless of whether there's, you know, and then we can we can look at, you know, having something like the

We can change this to the average.

And then also, put here.

And I'll just put here the size of the

Bien belle.

Sorry, it's not in there.

All right, so we can see here that, you know,

There's a range of different sizes of the length of content, but the important thing to understand is that regardless of how diverse the length of content is, each chunk It is mapped to 1024 embedding. So I just wanted to show you that part there.

All right. So getting back to the kind of diagram built into the documentation of the notebook here. So, you know, so we basically have embedding here. Now we need to have a vector search index because when you've got 1,024 different numbers and floats, we're going to be able to have a quick way to be able to have things that map in from...

Let me see if it finished. Yeah, okay. I'm sorry, I'm just going to start the next one so we have it all ready. Talk about that one here

All right so so this is this is a setup of the actual infrastructure of a vector search engines right because you've got We have 1,000 chunks almost, and we have 1,024 unique embedding decimals, right? So we have this search space of a million numbers.

that are spread across 1,000 columns. And the idea is that you're going to have some question that comes in that's going to be embedded using the same model that's going to be 1,024 numbers. And we want to see which one of those. those chunks is most similar to that other one, right? So in order to make that faster, instead of just doing SQL parsing on all those arrays,

We use a vector search index to make it faster. So this is the name of the endpoint that's being created. And then we're taking that same Table that has the array of floats and we're creating a vector store index version of that table that is being built on the embedding

We have to have a primary key. We also, you may have noticed, we had to enable change data feeds so that it knows exactly when there's a refresh, what, you know, based on the last refresh, what's changed. since the last run.

And then this will essentially populate that store so that it's available, right? So here's an example of using this endpoint for this particular question. All right, so this is the embedding. for this particular question here. And then this is an example of.

Okay, so we have here this embedding that has that question, right? So, we're asking that embedding... Into this query vector to do a similarity search. This is interacting instead of looking at the language. It's looking at the embedded version of that language.

And then this is returning the passages that you can see there's essentially regressing for five. Yeah, we're looking for five of them. So you can see that structurally there's five passages. So this is a quantitative opinion on which ones mathematically, based on the embedding, are the most similar.

Then a re-rank is a qualitative view. In other words, this is actually going to look at the text of the passages themselves, and it's going to look at the question. Not in the embedding form, but back as a language event, and then re-rank and return the top three in this case. So that's basically how...

The retriever part works in the solution development, right? Is that the question will come in, get embedded. The embedding will be then doing a similarity search. And then the re-rank will then return the chunks that are relevant for the generative AI app. And then lastly...

This is where we kind of put it all together.

So, here is...

This is where we actually build an app. It is going to take a question in. A question is going to come in here. It's going to be sent to the word embedding model. Then it's going to be coming back as a word embedding. That embedding is going to be sent to the vector search index.

And then the vectors, basically the vector and the language that are associated with this are then going to be, you know, It's going to be sent out. The re-rank is going to actually send the chunks into the document, and then this is what's sent to the LLM model that we'll be using. It's using a logo of DbRx, which is a Databricks-run one, but I think we're using Glom on it.

So, you know, there's a lot of moving parts of this part of the part that we saw already in in miniature was essentially just, you know, taking. Embedding the question on generative AI and then sending it here and then we saw the language that came out of it.

Then we sent it from the re-rank. We've done this part already, but now we're going to add the layer of the app interaction here.

So again, we're using the same index that we created. We're now creating a function that is our retriever function. We're passing in the name of the index and the endpoint. This is the embedding model that translates the language into a word embedding representation.

And so, um...

This is taking that word embedding and then taking the query that comes in from the retrieval, you know, that comes into the retrieval function and turning it into a vector. And then that vector, we're doing a similarity search, in this case using K, which is set to 10. So in our earlier example, we had five documents, or five chunks.

This is taking back 10 chunks. Then we have a function that's doing a re-rank that's using this.

It's flash ranking model that we're getting from Hugging Face. And then it's taking the query back in English, again, in the passages in English. And it's due a re-rank and returning, in this case, the top two documents. And so that's what actually comes back.

And then this runnable lambda is a way of wrapping the results similar to what we saw in the Lang chain. Part that we kind of skipped ahead for is that you can see here that this is really a language chaining That's occurring You know because We look here, run of a lambda's a lang chain piece here, right? And then we are invoking this retriever function based on that question. So these are the relevant documents. that come back from it, right? And we can see from a tracing perspective that most of the work is being done Not that much time, right?

The biggest thing is looking at how we wrap this stuff afterwards.

So, but again, that is just getting the pieces out in...

This is just the retriever component. This is not actually engaged a large language model integration like LL, like a LLama. or a, um, on it just yet.

Okay, sorry, I saw there's a couple of questions here. Should data be cleaned before embedding when reading HTML or retrieving it from an API? Absolutely, you gotta remember you pay by the token. when you're doing interactions. So, you know, whatever you're sending to the LLM should be as dense content as possible, right?

There's really no point in embedding tags from HTML raw, right? So you should be only embedding text that you have. And some people will do text summarization. as a pre-embedding task to be able to cut down on either the number of chunks. Or the size of the actual querying embedding, right? So yeah, that's what's happening there. And it's a great question. OK, and then Shivkumar, again, so a different model like dbirex can be used for doc embedding and query embedding.

And to answer a different model, I like low-end. OK, so it's a little bit confusing, right? Because this model here that we're using for the embedding point. It is still a foundation model, but it's a foundation model that is only good for embedding, right? In other words, you don't use things like Maverick or

sonnet or Gemma for embedding right embedding is kind of its own specialty topic. Because you're you're trying to have its its goal is to have The most generic way of understanding the content itself. There may be internally some representation that is in some of the layers in the actual large language model that you could argue is occurring.

But we're typically not extracting them, associating with an actual large language model. That'd be a foundation model that is not specifically for embedding. So, um, but, you know, to the other question, I mean, the other part of the question is that whether you use DV racks with these Lama, whether you use Maverick with these Gemma.

That's a question of which one has been trained on documents and been sort of tuned for the style of communication and the general language representation. If it's best for your business, right, that's, you know, that's not as technical a question that that more becomes a business question about which one maps to the types of conversations that you're having it managed.

So, okay, Ravi Kishore, how to deal with tables and PDFs, how to chunk the data in this case and with the LLM, understand the tabular data to answer your questions. That's an excellent question. I will recommend real quick here that...

There is a model that is very popular, and like I said, this is the type of model that you want to look at. Mistral was actually in the Foundation Models for a while. I expect they'll probably be back again. This is a type of model that's designed to be able to read not just text, but be able to crack open things like tap. So, to your point,

This is just an example of how to see the process from end-to-end in the simplest format. But text breaking from raw documents is a first mile. headache that may require a lot of cycles there.

So Renata, the re-rank is done with some sort of Euclidean distance that I just, I would say the Euclidean distance, it typically that when you do a similarity search, it's a cosine similarity is the actual math behind it, and that type of distance base.

And is everyone still able to hear me OK? Because I'm seeing my browser is goofy again, and things are. Going weird in my browser again. That was stupid.

All right.

Yeah, I can't see if anybody, if anybody can hear me, I'm gonna have to rejoin the conversation here. So, cause it's gone stupid again. I'm just going to close out of some windows here.

Yeah, I'm back again. Sorry about that. I couldn't see. It looked like my... My browser had frozen again. Anyway, let's get back to...

The content again real quick. Hopefully we won't have that problem again.

All right. So, let's see. You should be able to see my screen. Okay, good. All right. So, again, getting back to the last question that I was... Answering before things went strange. So okay, so Renata, the re-rank is, you know, re-rank is semantic. It's basically looking at what in language to language comparisons internally, it may be doing a Euclidean distance, I could tell you.

But the actual mathematical distance between all the 1024 points of the embedded question And all the embedded tongues is using a cosine similarity search, right? Rerank is done semantically. So I suspect that that's a little bit more complex model under the covers. But I don't know the internals of it.

Okay, so yeah, so the chunks, basically you do a similarity search on the embedding space, I mean in the embedded On the embedded version of the document and then using the primary keys on those columns that are in on those rows that are in the store, then you can return the entire document chunks intact. So that's kind of what's happening behind the scenes in the actual round trip that's happening there.

Um, so I want to get kind of so we talked about this part here. I want to go through the last pit bit of it, because I mean, the cherry on top that we haven't gotten to yet is we're. where we take all the things that has the chunks in it and then be able to put them into an actual interaction with, in this case, a Llama 3 model that we're looking at, right?

So here we're taking a chat model and we're invoking the what is generative AI message. But this is again, without the actual. This is just to show you a basic round trip that's happening in this cell. Again, very simple structure here. Now we're going to assemble.

that basic LM interaction with the retriever that we just built.

So here we're building a prompt template that's a little bit more complex to have some real system instructions and a place to put a context. This context is going to be essentially where the.

The chunks are going to be dumped, okay? And then the input here is going to be the raw message that comes in. So this is the structure of the prompt template. And now we can see here that.

We're creating, you know, so so this is this question answer chain is using this create stuff documents chain To just have the prompt and the champ model together into one one object that we can compose, okay? And then here the chain is using a create retrieval chain, which is again a special function inline chain.

for chaining retrievals. And this is our get retriever function that we had originally that you know the question comes in in English, gets embedded, goes to vector search index to get a quantitative similar search rank and then a re-rank for the quantitative for the similar research, qualitative for the embedding, the language search. And then it's passing that into the question answer chain.

And it's unwrapping those documents there. Let's see there. So the most similar ones I'll return. Thank you again. Like I said, it's two different opinions, right? It's a broader list for quantitative. And then there's a sanity check on quality, right? So it takes both. So those are between, you know, so, you know, in the rag itself, right, how you make chunks.

What embedding you choose and sometimes you have to fine-tuning on war embed, right? That's another thing that I'll put up on

That you commonly will have to do. And another technique that people will do is they'll also do synthetic data, which is where you create, you use LLMs to create other versions of the text, the documents that you have a broader language scope that you're looking at.

I just want to put that part in there. Anyway, all right. So essentially, this here is what ties everything together, ties in the LLM. piece that has the system prompt that's going, that's going to be sent to, to Salama three and our retriever that puts those in there together, right? So that chain is what we invoke.

with this question going in. And so this is the more detailed response we have based on those chunks that come out. And we can see here that we have a much more complex trace that we're looking at, right? If we look at the time spent. The retrieval of documents that is actually happening with the vector search index is a pretty small piece.

of it. This is essentially, so this 0.7 seconds is where the embedding occurs, the celerity search occurs, and then the re-rank occurs. And then everything else is what is around The process.

So here's where all the chunks are.

That's the output there. All right, so getting back to, I think it was Shukumar's question about tracking, right. We turned on the autolog, and so here we're doing an infer of a signature, and we're doing a run so that it will actually put these, you know, so it'll have a place to be able to put things.

And we're logging a model. We're passing in this name for the model itself. We're specifying a function because It's gonna have to have enough information on what Delta table has the chunks in it which Delta vector surge index has the. It has the word embeddings in it, what end point we use, all that kind of configuration, what libraries we need, and essentially puts it all into one location, right?

We can click here, and we can see...

That it's, these are the artifacts.

So the model itself is looked at a series of steps.

So, like, the actual code that's doing the retriever is in...

probably in this step. Let's see in the step you know what tells us yeah. So um and so one of these is the part that's for the retriever. One of them is for the lang chain parts. We can look at the ML model here, and we can see that this is the input type.

of just a string, and the output is a little bit more complex. But most importantly, the model is now registered into UNITADLOG. We can put permissions on it to decide who gets to use it and how to manage it. We can also click and serve this model so that we can deploy it into an endpoint on a Flask app.

And have that be available for immediate usage in applications off of the Databricks cluster there.

Look, I know we moved ahead a little bit for the first half, but like I said, I feel like we covered core concepts of the big picture of what happens in Retriever. And you can see how you use a very basic set of chaining in even the simple solution development work.

But just to recall, this is essentially the vector index table that has the vector store in it. That is actually being used from a compute standpoint. It's being written to by this endpoint here.

And that's what queries it.

All right. So we have one more minute. Let's see. It's serve the model. Is it is there an option paper token? Okay. So there's a different pricing based on vector search index. I'm not up on exactly what that part is. The paper token. is how everything is for using foundation models. Until you're getting your production scenarios, then you talk to your account executive about trying to have a provision throughput, which is essentially saying.

I need to have a certain number of tokens per second with a certain, you know, throughput, right? So...

Oh, the notebooks. Okay, so that's a quick question I can answer here before we call it, is that if you go into Uplimit, go under Materials, And then there'll be some examples for each of the weeks because each of the weeks has a different workspace. Let me just see. I'll just bring up a window real quick to show you how to get to it.

Real quick, so yeah, so all right. So if we look here under materials, you can see there's demos and lab sections, anything that's a lab section. It's going to have a link to Vocarian. So then you just click on, and each week has a different workspace. So you have four total different workspaces. I don't think there are any, yeah, there's no labs in the last week, so that's review topics.

But this access will get you there. And also, in the discussion, there's an early post. That I think had this is what threw me off in the discussions. I think there is there's an introduction to talk about this everything being up last week. But yeah, so so this document here in announcements.

It also has some details about troubleshooting if you have problems with vocarian.

Okay, um...

So, a flipper is an option for custom regmods with use embeddings. So, what I'm saying is that, okay, so embeddings you can use. You don't have to use a Databricks foundation model for word embeddings, right? You can build your own model. And, you know, if you download something from Huggy Face that you build your own embeddings for.

on your own corpus, right? It's a separate modeling exercise, but that one's essentially just, you know, whatever you invested in as far as, you know, usage goes. If you're using the embedding models that Databricks gives you, it's going to be, you know, paper, paper token.

And then provision throughput if you have a high enough volume, right?

I'm not exactly sure how the pricing works for Mosaic.

So I'll just show you real quick. So the vector search index part has its own pricing model. It is kind of its own type of compute.

Basically, as you use it, this is the kind of costs that are associated with it. Run a similarity search is the part that actually uses, you know, when you do refreshes and when you do searches these are the The cost that you're looking at for that type of stuff, and it's a serverless. So like it spins basically just as you use it. This is what you get charged for. So.

All right, well, um, let's see here. All right. Um, yeah, last thing I'll do just real quick before we go. I know I'm way over here, but like I said, I feel bad we got off to the wrong. We had to. Twice I had to restart because of technical issues. I just have to reduce my number of windows nowadays. I'm not sure why that's happening.

But anyway, last call I'll do here is just put my LinkedIn profile here, just in case anyone wants to keep in touch. And again, thanks, everybody. I don't know if I'm gonna be seeing you for the other sessions.
		

###