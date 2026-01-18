# Week 2: Generative AI Application

**Development**

[1.LAB - Planning an AI System for Product Quality Complaints.ipynb](Week%202%20Generative%20AI%20Application/1.LAB_-_Planning_an_AI_System_for_Product_Quality_Complaints.ipynb)

[2.LAB - Building Multi-stage AI System.ipynb](Week%202%20Generative%20AI%20Application/2.LAB_-_Building_Multi-stage_AI_System.ipynb)

[3.LAB - Create a ReAct Agent.ipynb](Week%202%20Generative%20AI%20Application/3.LAB_-_Create_a_ReAct_Agent.ipynb)

[**LIVE: AI Evaluation for LLMs and RAG Systems** ](Week%202%20Generative%20AI%20Application/LIVE%20AI%20Evaluation%20for%20LLMs%20and%20RAG%20Systems%2024fc387961098052a9dbd28023b326f3.md)

# **Module 1: Foundations of Compound AI Systems**

[**LAB: Planning an AI System for Product Quality Complaints**](Week%202%20Generative%20AI%20Application/LAB%20Planning%20an%20AI%20System%20for%20Product%20Quality%20Comp%20249c3879610980eb8cd5cabe26bc8a0e.md)

[**LAB: Create a ReAct Agent**](Week%202%20Generative%20AI%20Application/LAB%20Create%20a%20ReAct%20Agent%2024dc3879610980d6a278ddff03ec6260.md)

## Learning Goals

In this module, you will learn to:

- Explain the shift from models to compound AI systems
- Describe various types and components of compound AI systems
- Define intent, task, and pipeline
- Discuss intent classification and chain-building steps
- Describe the intent behind each prompt in a chain
- Distinguish between an LLM task and an LLM-based chain

## **Defining Compound AI Systems**

Summary

Understanding Compound AI Systems

Compound AI systems combine large language models (LLMs) with other components to achieve state-of-the-art results. Unlike standalone models, these systems integrate multiple elements such as databases, internet search capabilities, and other tools to form chains or systems that deliver superior performance. These systems are defined as solutions that tackle AI tasks using multiple interacting components, including calls to models, retrievers, external tools, and even other models.

### Examples of Compound AI Systems

- **Prompt Engineering**: A simple compound system combining LLMs with prompt generation logic (templates or auto-generated prompts) to improve model outputs
- **Retrieval-Augmented Generation (RAG)**: Enhances LLM performance by combining it with external datastores (vector databases or structured databases) to provide relevant context
- **Agent-based Chains**: Systems where LLMs perform planning and reasoning to determine execution paths rather than following predefined workflows

### Decomposing AI Tasks

AI tasks can be broken down into:

- **Intents**: Single objectives that may consist of multiple tasks
- **Tasks**: Specific operations that align with LLM capabilities

For example, analyzing sentiment for Japanese customer reviews can be decomposed into:

1. Translation (Japanese to English)
2. Summarization (compressing information to fit context windows)
3. Sentiment analysis
4. Classification of feedback based on business logic

Benefits of Compound AI Systems

- Easier management of complex systems by breaking them into manageable components
- Overcoming context window limitations of LLMs
- Improved performance and reduced latency
- Creation of reusable workflows and components
- Ability to optimize individual components separately
- Better modularity and application of engineering best practices

### Design Considerations

- LLMs perform better when constrained to one task at a time
- Modern AI applications typically involve pipelines or chains of tasks
- Breaking down complex operations improves system performance
- Consider the input/output relationships between components
- Design systems that can handle tasks like summarization, sentiment analysis, translation, and question answering as separate but connected components

The power of compound AI systems comes from their ability to combine specialized components in ways that overcome the limitations of individual models while leveraging their strengths.

Notes

![image.png](Week%202%20Generative%20AI%20Application/image.png)

![image.png](Week%202%20Generative%20AI%20Application/image%201.png)

Transcript

What is a compound AI system? Real complex systems that achieve state-of-the-art results aren't just models, right? They're not just a large language model working on its own. It's typically a large language model in conjunction with other components.

Things like databases, the ability for it to search on the internet, things like that into a system or a chain that allows it to achieve its state-of-the-art results. So what are some examples of compound AI systems? We've actually already talked about a few of them in our other courses. For example, prompt engineering is an example of a really simple.

compound AI system, right? You're combining an LLM with prompt generation logic, whether that is a template, whether that is auto-generated via frameworks and libraries. But the idea here is through prompt engineering, we're able to improve the output of the model.

Versus just giving the questions directly to the model. We have RAG, where we boost...

The performance of a large language model by adding and combining it with an external datastore, whether that is a vector database or or a structured database that we connect to with some type of text-to-SQL system or something like that in conjunction with it, right? And today we're gonna be talking about a couple more different.

architectures, things like agent-based chains and orchestration chains, where instead of us defining every step in a workflow or pipeline that we're traditionally used to in a lot of software and application, These LLMs are able to do a little bit of planning and reasoning. So we want to take advantage of that. And what we can do is let the LLM figure out the plan and observations and execution path to go and solve some of our problems.

Let's go and talk about one system that we already know. That one is RAG, which is really an example of a simple AI system. And if you think about RAG, it's combining two things. It's combining prompt engineering, the idea of few-shot learning and context-driven learning to improve the performance of the model, and

to pull in an external data store to provide as that context to that prompt. And with that, we can improve the overall system's performance, right? To be able to answer questions that are more relevant or more domain specific. So really, if you think about it, a compound AI system is defined as a system that tackles AI tasks using multiple interactioning components, including multiple calls to models, retrievers, and external tools, or even other models.

Agent-based communication, where they're talking with other agents. How do we go and break down or think about decomposing these AI tasks into these systems and components? For example, we're going to use an example here, which is given the objective of building a system to analyze sentiment for Japanese customer reviews, you can think about this problem at a high level, which is that's what we're trying to do. But in order to engineer a system or solution, we need to break it down into smaller pieces.

And typically one way we can think about that is intents and tasks. So you think of an intent as a single objective that we have that has multiple intents and an intent is something that consists of one to many tasks. And those tasks can then align to particular things that an LM or a model or a system can do. For example, things like translation or summarization.

So for in this example, for Japanese customer reviews, some intents that we might have is translation. In order to go and calculate the sentiment of this review, we first need to translate the Japanese customer review into English. That's one intent. We can then, from there, take the translation and summarize it. A lot of these LLMs can't just take unlimited sizes of data as input or context. So it's very common to compress that with some type of summarization.

Then analyzing its sentiment could be a different intent.

And then once we have the sentiment, we can then classify the type of feedback provided based on our business logic, right? Is that good feedback or is that negative feedback? Then be put together into a pipeline to go and complete these. So let's dive a little bit deeper on the concept, right? If we look at it, we have a system that we're trying to build, right? That system could be to go and do the Japanese customer reviews, or in this case, it could be used to create personalized responses to customer questions or a QA chatbot.

And then that system would be comprised of multiple intents, right? So each intent would be one of those objectives that we're doing, such as translation, summarization. Sentiment analysis, classification, things like that. And then each of those intents might require tasks for us to go and do, right? We might need to go and retrieve some information about the customer before we can create the message and things like that.

So, when you're looking at AI systems, the power of LLMs is that we can go and use them to do a lot of these tasks. And a lot of these agents can do multiple tasks, but what we've found is they do better when we design the LLM to do one task at a time, right?

The more constrained the task, the better the performance typically, right? For example, we can have them do things like summarization, sentiment analysis, translation, zero-shot, few-shot learning, conversation chat, QA. The list goes on. Today we almost have models and

Task or almost anything that you want to go and do, especially now we think have things like image generation, video generation models, all those kind of cool things. So if we really look at it right today. We're no longer really just building applications that just do a single task. We're actually building applications that do a pipeline or a chain of tasks that are combined together in order to complete those more complex intents and objectives.

In this case, you can see that instead of a single task, we have multiple tasks. This could be a task due to summarization, and then we might go and then use that summarization to go and do sentiment analysis, and then we might go and do something else after that.

Compound AI systems. Why would we want to do that and what are some reasons of why we want to do it? One, I think at the high levels it makes it easier for us to grasp these complex systems and break them down into pieces that we can manage and develop.

But the other thing also is when it comes to LLMs, if we go and just build a solution, for example here, get the sentiment of many articles on a topic, and we just send all the articles and ask it to go and generate the sentiment, that's going to overload most LLMs, right?

They have context windows of limited size, right? And we can't just throw everything at it. Right. It's going to lead to an issue where it runs out of context length. Right. So that can be a problem. So another reason why we do this is by breaking it down. We can also get better performance. We can also get better latency out of it. Right. So in this case, we can break it down into two stages, one in which we summarize the articles first.

Right. Basically reducing the amount of. data that we send into the context, and then by sending only the summaries, the sentiment LLM can then process all those articles. That's an example how we can get better performance, better modularity, by doing all.

So this helps us build reusable workflows, right? We might have these tasks being used elsewhere in the organization, so we can share that with others. And it also allows us to optimize those individual components separately, right? And apply these best practices when it comes to engineering.

Now we need to look at the outputs from our engineered prompts, look at inputs, and look at now that we understand the ideas of chaining and how do we go and do this, how do we actually go and design this, right? And what does actually get involved?
		

## **Designing Compound AI Systems**

Notes

![image.png](Week%202%20Generative%20AI%20Application/image%202.png)

### **Application Development Life-cycle**

***A systematic approach to designing compound AI system***

1. **Analysis**
    - Define the project's objectives and user requirements.
    - Define the scope, functionalities and constraints of the system to be developed.
2. **Design**
    - Outline the architecture, structure, and behavior of the system.
    - Address technical challenges and constraints.
3. **Development**
    - Coding and building of the system.
    - Rigorous testing to detect and rectify issues early in the development process.
4. **Production**
    - Deployment of the system into the production.
5. **Monitoring**
    - Assessing the performance, usability and effectiveness of the deployment system against predefined criteria and benchmarks.

### **Intent Classification and Chain Building**

**01. Identify Intents**

- Define possible intents based on sample user queries
- Define intent dependencies; are they sequential or parallel tasks

**02. Identify Tools**

- What tools do you need to accomplish a task?
    - Web search
    - API interaction
    - Code execution
    - Text-to-speech, speech-to-text service
    - etc.

**03. Build the Chain**

- Build a workflow based on identified tasks
- What architecture is needed to solve the problem
    - RAG
    - Text2SQL
    - etc.
- Iterate the process as needed

![image.png](Week%202%20Generative%20AI%20Application/image%203.png)

### Transcription

Now that we understand why we want to go and do this and the things of how we want to decompose and get better performance and reliability out of it. What's the process of how we do this, right? When you look at software engineering, we can take a lot of the ideas from the software engineering world, such as the application development lifecycle, right? So if you ever have built software before, typically we start with analysis.

The idea with analysis is we need to go and work with our business and stakeholders to understand what's the objectives and requirements for our application. We need to define the scope, functionality, constraints, and success criteria for the system that we want to develop.

Once we get that business level understanding, then we can go into the engineering, which is the design. So what's the architecture going to look like? What's the structure? What are those intents that we're going to go and choose and the behavior of the system?

And then we can look at the technical challenges and constraints, right? What APIs, SDKs, right? What frameworks are we going to use to go and implement? And once we understand that. Then we can actually get into the development. That's where we actually get our hands on the keyboard, write the code, build the system, test the system, make sure that it works. Now, in generative AI, testing is a little bit more challenging. We have another module to talk about that.

Right? And then we can talk about things like production, how we get into production, develop the system, productionize it, scale it, and then monitor that system in production to make sure that it's performing well, that it's working, and that our customers are getting value out of it.

All right, so.

A lot of things that we don't cover production monitoring in this module. It's something we cover in our other modules in the course. All right. OK, so with that, let's go and jump into intent classification and chain building. I like to think of intents and chains similar, but in the world of generative AI, those intents are typically implemented as chains.

All right, the first is identify the intents. What are, if we look at the system design, what are the high level intents or tasks or components that we are trying to go and do? It's typically how I think of this. One defined task that we're trying to do, right? Whether that's summary translation, that's something you need to define for your organization and what you think that level of abstraction should be.

All right, so we've defined those possible intents based on the user queries or based on our requirements. Then we need to look at those intents and...

Then what are the dependencies? Is this need to happen before another? Can they happen in parallel? Things like that. Once we understand a high-level logic, then we can look at how do we implement that. So identify the tools. How do we actually accomplish that task?

Is it a web search? Is it an API call to a database? Is it running code, right? Is it a model that's going to be doing text-to-speech or speech-to-text, whatever that might be, right? And then once we have that, we can then build the chain to complete that workflow.

Right, so that might be a RAG, Texas SQL, whatever that's needed, right? So we're gonna go through an example in a bit. So we talked about RAG. So here's an example of a architectural design for RAG. And if you look at RAG at a high level, it's really.

. . . . . . . . . Taking those requests and those responses from our search and then building the prompt or the augmentation of the prompt, right? So that's what we're doing here, right? Grabbing the summaries, right? And then generating those summaries and then building the content.

---

### Summary of Compound AI Systems Design

Compound AI systems combine large language models (LLMs) with other components to create more powerful solutions than standalone models. These systems integrate multiple elements such as databases, search capabilities, and specialized tools to form processing chains that deliver superior performance.

### Key Benefits of Compound AI Systems:

- Improved performance through specialized components
- Better management of context window limitations
- Enhanced modularity and reusability
- Ability to handle complex tasks through decomposition

### Design Approach:

1. **Analysis:** Define objectives, requirements, scope, and constraints
2. **Design:** Create architecture, identify components and their relationships
3. **Intent Classification:** Identify specific tasks and their dependencies
4. **Tool Selection:** Determine appropriate tools for each intent (web search, APIs, models, etc.)
5. **Chain Building:** Develop workflows connecting components into a functional system

### RAG Architecture Example:

The demonstration explored a question-answering system with the following components:

- **Search Stage:** Retrieves relevant documents using vector search
- **Summary Stage:** Compresses retrieved content to fit context windows
- **Context Stage:** Compiles summaries into appropriate context
- **QA Stage:** Processes the question with context to generate the answer

When designing each component, developers should consider: intent/purpose, proper naming conventions, dependencies/libraries, and input/output signatures.
		

## **Demo: Deconstruct and Plan a Use Case**

Notes

![image.png](Week%202%20Generative%20AI%20Application/image%204.png)

![image.png](Week%202%20Generative%20AI%20Application/image%205.png)

![image.png](Week%202%20Generative%20AI%20Application/image%206.png)

### Transcription

Alright, so that's what we're going to do here. We're actually going to jump into a demo. I'm going to go jump into the notebooks. We're going to go through each of these kind of components, or intents, and look at... How do we define the APIs, the interfaces, understand the dependencies, and the components needed to go and build that, right? So in that, we're going to talk about what it looks like to build the run search, run summary, run get context, run QA stage, and then we'll look at full multi-endpoint.

Car architecture, where we have identified at the end of this, kind of the interfaces, the flow, as well as other dependencies that our system might rely on. All right, let's jump into a demo. And this demo is really talking about what we just talked about in our slides, which is how to plan a compound AI system architecture. So we're gonna go over that architecture diagram and then dive a little bit deeper into how do we go and look at each of those components in stages?

And then what would that kind of look at like? The high level when you look at the code. Things we want to think about when it comes to building out a system. In this demo, we'll talk about doing that in Python. We'll talk about really the goal here is to scope.

The functionalities and constraints of each of the components in the system, and outline the structure and relationship of each of those components, and address some of the technical challenges. So then when it comes to implementation, we know everything that's involved before we start building.

By the end of this demo, you should be able to apply a class architecture to the stages during this decomposition phase. We'll be able to explain the conventions that map the stages to class methods, and then plan what methods and attributes are used to write a compound application and the various components in a compound app.

To start off, we're going to run some of the requirements. I've already ran this earlier. It's basically going to install some libraries. In this case, we're using GraphViz to visualize the architecture to make it easier for you to see in HTML. And then we're going to install a couple libraries right here. And then we define two functions here that are going to be used to visualize that graphic that you saw on the slide. So it's just some HTML code that defines the graph that you see. So I'm not going to go into it here, but it's just all the HTML code that's used to generate that.

So. This is to create the HTML, and then this is to highlight a particular stage in the HTML. So they're helper methods to help us visualize what we're doing. All right, overview of the application. So when we're looking at an application, today modern generative AI applications aren't just a single LLM call.

They're actually an LLM call, separation between those components and the interfaces and those things. So that's really the thing that we're going to focus here. And when you're looking at each of these stages, the things we want to consider is intent. What is the goal of each component?

Naming, how do we want to name it? There are conventions around this. I think if you look at the documentation on the Python documentation, there's actually conventions around this in the world of Python, such as run underscore for everything that we're going to use in our examples here.

When we're writing software, we need to also be aware of the dependencies or the libraries that we're using when we're building the application. Without that awareness, then when it comes to deployment, there can be a lot of challenges and things. So the goal here is to understand what do those components depend on.

And then the actual thing that we think of when we think about coding, which is the signature, which is the input and the output arguments for all of that. What do we need to feed the function, and then what does the function respond to, or the output?

All right, okay, so let's go through it. So let's go through the high level architecture first again, and then we can dive into kind of the individual components. So again, this is the compound application. We have the beginning. With a question and the end is the answer that we want. So if you think about it, it could be something like a chatbot that we use or a chat assistant. Now for this to work though, there's actually a couple pieces that are going to happen. We're first going to go and do a search.

So if we're building kind of an application like this, a RAG is a very common application architecture. If you actually look at it, this is actually a RAG architecture. We need to go and search for relevant documents. So in that case, go and retrieve some external information and grab that.

So that's our retrieval piece. We then have right here our summary piece. Very often, we can't just feed the data as is to the large language model. So what we're actually going to do here is we're going to go and compress the original documents by by running a summary function on top of it. So we'll talk about that. And once we have that, we can then grab the summaries, compile those into the context that we're gonna use to then feed to our model. So here, we're gonna take it, compile it into a context, and then we're gonna use that context and then feed to our model to actually answer the question.

And then we get that as output. So, really, if you look at this, the QA chatbot is actually comprised of a couple different steps here. What we're going to do is we're going to go into each of those steps. So, the first step is that run search stage. If we think about run search, that's our retrieval piece of our RAG architecture.

So here we're going to define the run search, right? We're going to give it a name. Search seems appropriate here. If we look at search, what are we going to do or how are we going to perform that search? And very common when it comes to RAG architectures is using something like a vector database.

Now in Databricks, the vector database that we might use might be Databricks vector search. Now, if we're using Databricks vector search. And we might use something like VectorSearchClient to go and perform a search. If we're performing search, we typically need to perform that against a VectorSearchIndex. What are some of the methods and things that we would use to go and do that? I'm going to go ahead and show the solution here, but the practice here would be, we would want you to go and figure this out yourselves.

You might go to the documentation. But for VectorSearch, that would be VectorSearch.index.getIndex() and VectorSearch.index.similaritySearch() to perform the search. When we have that, what are the arguments for our application? If you're working with Databricks VectorSearch, we need to have the endpoint.

What's the VectorSearch endpoint? That's why we do this. Vector search API, and it might take some additional parameters, what column we want to search against, any filters, the results that we want to go and configure. Those are some other things that we might want to add to that.

And then the output, typically if you're looking at Databricks VectorSearch, it returns a dictionary, and that dictionary is going to include the results as well as pagination tokens if we get a lot of results back. So really, the key thing here is understanding how this works, what are the inputs and the outputs, and a lot of this is to help us understand what we need before we even get into the coding phase.

And one big thing here is the idea that we need to go and connect to a vector database. I'll get back to that in a moment. That's one dependency we discovered as part of this. All right, let's jump into another component. Next one is summary. To run summary, the idea here is in a lot of cases when we're working with LLMs, especially in RAG, is that the LLMs have a limitation on the context window. We can't just feed it unlimited data. Typically they have a limit on how much data they can process as input.

So because of that, what we're going to do here is we're going to do some processing on the results from our search component. So instead of feeding the raw documents, we're going to go and summarize those documents. That's what this is doing here, is we're actually going to go do a summarization of the documents, and I'll show the answers again here, but we're going to do that.

Now how we're going to do that in this case, our implementation, is the idea is we're going to use an LLM to summarize. the material we get from our vector search. That's what we're gonna do. Now, if we wanna use an LLM in Databricks, we wanna use the Databricks deployment client to go and make a connection to the Databricks foundational models API. So we have these two dependencies.

We need to know what model to actually go and talk to in the endpoint. So we have this dependency here that we want to go and use connecting the Databricks. And then once we have that, we're missing kind of the LLM here. That's something that would add here and then signature inputs.

Typically, that's going to be the content and then the question. In our case, the question is, summarize the input. And then here, these are additional, whenever you're working with LLM, configurations around that LLM, the prompt, and then the results we should get back.

It should be the text we get back. That's an example for that. Here, the answers don't give us everything, but that's part of the process. The idea here is sometimes we might not catch everything, and as we go through this process, we're able to catch those pieces that we're missing.

Now, in this case, the key thing that we identified is if we're using a large language model, we're gonna need this dependency of connecting to. The Databricks MLflow client and configurations for that, as well as the prompt to go and do the summary and things like that. So finding those pieces. So that's a summary. And really here, we're just looking at how do we do a summary for a single record that comes from our server.

I'll give this as your homework to go and figure out here. But it uses something like AsyncIO. You don't need to understand how that works, but it allows us to basically parallelize the tasks and track those tasks as we complete them all in parallel. But the inputs and outputs here are very similar, right? You would probably have input is the dictionary of all of our results from our run search.

And then the output here is going to probably be a dictionary as well that we're going to feed into our getContext component, which is what I'm going to talk about next. So next is our getContext component. And the getContext component really is how do we go and just take all of the, you know,

information that we have summarized and compile that into a piece that we're actually going to go and pass to our large language model to use to go and get an answer, that augmented prompt. So that's really what we're doing here. And there's different ways we can go and do that.

In this case, we're also going to go and do a sort, so we might sort. The results based on that and that's what we might go and do here and then concatenate it. So we're really taking in a dictionary as our input, and then we'll get out a plain text string that we can then use into our

So we have that. But you can see here, really, there's no dependencies here. It's really just, we're just using some Python to do some concatenation. But you could make it more complex, too. The idea here is, it takes in a dictionary of results. Summarize the results and it outputs a concatenated context that we pass through the model. In this case, we're just implementing it with a simple sort, but imagine you could use other strategies. You might go and use Spark to go and do this sort at scale.

You might go and do something else with this. It's up to you. But the idea is, by modularizing this and defining what the inputs and outputs are, It lets us hide away that and abstract that complexity. But anyways, input are augmented search results and our context.

It is a string as output. So once we have that, then the last piece of this is the QA piece, which is where we actually use a chat model to go and answer the question finally. All that was really like, if you think about just data preparation to give to the LLM to think about it, that's what we have here.

So very similar because we're using LLM model, can be similar to that run summary. And then we're gonna pull in the Databricks deployment client. For our configuration here, we need our endpoint just like before. But instead, when we look at these parameters for using it, our context and our questions can be a little bit different. Our context here will typically be the context from our previous component.

Our question might be the user question that we had from the very beginning, and then our QA prompt might be providing that in. to tell the model that, hey, based on this context, can you answer using the content? And then we get the result out, and then we can grab the message. All in all...

We went high level of what are all the components in a RAG system. We talked about the different pieces, how we need to think about each component, what the inputs and outputs of each of those components look like, what the logic or intent of each of these components, of what they're supposed to do, and by decouplizing, or decoupling,

Decomposing that into those pieces, it can make it easier for us to understand what's going on and wrap our heads around the complexity of the system. By breaking it down into smaller pieces, they become more manageable. That also makes it very easy when we look at our code that finally we put it all together, you can see the code that's very easy to understand. We're doing a search, we're augmenting the search results by doing our summary compression. We then generate the context, then we pass the context to our model to get a question.

And then once it processes the question with the context, we get an answer back and we can then respond back. And that's our main method that puts together the entire RAG architecture. And if you look at it, it's pretty simple. The question is the input, the answer is the output as a string. But behind the scenes, there's all of these components working together.

to make that happen. All right, other thing that we wanted to talk about here is overall with our application, we also identified dependencies, which are very important because if it comes to productionizing, we need to know if it depends on other systems and services.

And what we found also during our component, the composition process, we found that the run search depends on a search database, or in this case, Databricks Vector Search. So that's something that we need to be aware about. Our summary component here is using an LLM to perform that summarization. So we need to think about model serving and what model we're using for that summarization process. And then for our run QA, we're using a chat bot or a chat model to go and process the question and the prompt.

So we also need to think about, in model serving, what model we're using for that as well. So with that, in conclusion, really high level looking at a simple compound AI system, in this case, a RAG system. That's what we're working with. That's very familiar, but really breaking it down into its individual components and understanding what each of those components are and then the dependencies that they may have.

And it's very important when we're working with software architecture and design to be aware about this. And that's one of the new things when it comes to generative AI is that we're no longer just building models. We're building these systems. And it's good to have a high level understanding of what the system looks like before we go and start building.

## **Summary**

This transcript discusses the architecture and design principles of Compound AI Systems, particularly focusing on Retrieval-Augmented Generation (RAG) systems. Key points include:

- **Definition:** Compound AI systems combine large language models with other components like databases, search capabilities, and tools to achieve better performance than standalone models.
- **RAG Architecture Components:**
    - **Search** - Using vector databases (like Databricks Vector Search) to find relevant documents
    - **Summary** - Summarizing search results to fit within LLM context windows
    - **Context Generation** - Organizing and formatting summarized information
    - **Question Answering** - Using a chat model to generate answers based on the context and question
- **Implementation Details:** The transcript explains how each component works in a Databricks environment, including necessary clients, methods, inputs, and outputs.
- **System Dependencies:**
    - Vector search database
    - LLM for summarization
    - Chat model for question answering
- **Benefits of Modular Design:** Breaking down complex systems into individual components makes them easier to understand, manage, and improve.
- **Architectural Approach:** The presentation emphasizes the importance of understanding system architecture before building, as generative AI involves creating systems rather than just models.
		

# **Module 2: Building Multi-Stage Reasoning Chains**

## Learning Goals

In this module, you will learn to:

- Define the main concepts of multi-stage reasoning systems
- Describe LangChain and its main components
- Describe Databricks products and features for building multi-stage reasoning systems
- Describe the benefits of using composition frameworks in AI system development
- Explain how multi-stage reasoning is a more accurate representation of how the human mind handles problems

## **Introduction to Multi-stage Reasoning Chains**

Summary

Paradigm Shift in AI Development

- Evolution from traditional retrieval systems to generative AI that can reason and synthesize information
- New challenges in building systems that generate rather than just retrieve information
- Need for new frameworks and tools to implement multi-stage reasoning systems
- Moving from defined problems to systems that solve novel problems

### LangChain Framework

- Software framework designed to help create Gen AI applications using large language models
- Makes applications context-aware, able to reason, and interact with various data sources
- Key components:
    - **Prompts**: Structured text inputs guiding language models to produce desired outputs
    - **Chains**: Sequences of automated actions that process queries and produce outputs
    - **Retrievers**: Interfaces returning relevant documents based on unstructured queries
    - **Tools**: Functionalities an agent can activate (APIs, databases, custom functions)

### Alternative Frameworks

- **LlamaIndex**: Data framework focused on structuring and indexing data for LLMs
    
    Specializes in indexing, storing, and querying for retrieval components
    
    - Components include models, prompts, indexing, storing, querying, and agents
- **Haystack**: Longer-established open-source Python framework
    - More stable API but may lack newer features like agents
    - Good for document retrieval, text generation, and summarization workflows
- **DSPy**: Framework moving beyond manual prompt engineering
    - Uses "signatures" (declarative modules) to define input/output relationships
    
    "Teleprompters" optimize or compile prompts automatically
    
    - Higher learning curve but popular for moving beyond manual prompting

### Databricks Ecosystem for AI Development

- **Foundation Model API**: Managed service for popular language models
    - Instant access to state-of-the-art models (Llama 3, Mixtral, DBRX)
    - Pay-per-token pricing for low throughput, provisioned throughput for production
    - Support for external models (AWS Bedrock, Azure OpenAI)
    - Unified interface for deploying, governing, and querying AI models
- **DBRX**: Databricks' own open-source LLM
    - Available as DBRX Base (pre-trained) and DBRX Instruct (fine-tuned)
    
    Optimized for enterprise tasks:
    
    - Language understanding (for RAG applications)
    - Programming (coding assistance, text-to-SQL)
    - Reasoning (for orchestration and agent-based workflows)
- **VectorSearch**: Databricks' vector database implementation
    - Built on the Databricks Intelligence Platform
    - Integrated solution for implementing vector search indices

### Framework Selection Considerations

- Features, stability, control, and integrations vary across frameworks
- Performance and scalability considerations differ by framework
- Many frameworks are still evolving with rapidly changing APIs

Notes

### LangChain

### Introduction and concepts

- A software framework designed to help create Gen AI applications that utilize large language models.
- Enables applications to be context-aware, reason, and interact dynamically with various data sources and environments.
- Includes components for building chains and agents, integrations with other tools, and off-the-shelf implementations for common tasks

### Main components

**Prompt:**

A structured text input designed to **communicate a specific task or query to a language model**, guiding it to produce the desired output.

**Chain:**

A **sequence of automated actions or components** that process a user's query and produce a model's output.

**Retriever:**

An interface that returns **relevant documents or information based** on an unstructured query, often used in conjunction with indexed data to enhance search and retrieval capabilities.

**Tool:**

A **functionality or resource** that an agent can activate, such as APIs, databases, or custom functions, to perform specific tasks.

### LLamaIndex

Data framework that enhances the capabilities of LLMs by structuring and indexing data to make it easily consumable.

Components:

- Models
- Prompts
- Indexing and storing
- Querying
- Agents

### Haystack

Haystack is an open-source Python framework for building custom applications with LLMs, focusing on document retrieval, text generation, and summarization.

Components:

- Generators
- Retrievers
- Document Stores
- Pipelines

### DSPy

Framework for programming with LLMs and retrieval models (RMs). It provides a structured and composable approach to tasks involving LMs, going beyond manual prompting techniques.

**Components:**

- **Signatures**: declarative modules that guide LLMs, following a Pythonic structure. Examples include ChainOfThought, Retrieve, and ReAct
- **Teleprompters**: optimizers that "compile" a program into instructions, few-shot prompts, or weight updates (fine-tuning) tailored for a specific LM.
- **Automatic Compiler**: an automatic compiler that traces the execution of a program and generates high-quality prompts or automatically fine-tunes LMs to internalize the task's procedural details.

### Foundation Model API

Access and query state-of-the-art open generative AI models

Features:

- Instant access to popular foundation models.
- Pricing model: pay-per-token for low-throughput applications and provisioned throughput for high-throughput.
- Users can integrate external models, such as Azure OpenAI GPT models or AWS Bedrock Models
- Unified interface for deploying, governing, and querying AI models

Some of the supported models and tasks;

| Model | Task type |
| --- | --- |
| DBRX Instruct | Chat |
| Meta Llama 3 8/70B Chat | Chat |
| Llama 2 70B Chat | Chat |
| Mixtral-8x7B Instruct | Chat |
| BGE Large (English) | Embedding |

Up-to-date list of supported models

Transcript

Introduction to multistage reasoning chains. When you think about traditional software and you think about software that we build today, we're really moving into a different era and paradigm of how we go and develop and build our applications. Right. If you think about it, a lot of the things that we've built up to this point are really retrieval systems, right? Everything we built, all the software, the stacks, is how do we scale and build?

systems for information retrieval, whether that's retrieving information about my shopping history or my orders or retrieving information about some historical figure or something for research that I'm trying to do. But a lot of it, for the most part, are really

powerful systems that we built to search and find information, right? And with generative AI, the reason we call it generative is we're moving into an order of magnitude where now these systems not only can retrieve information, but they can look at that information that they retrieve and reason on that and synthesize that information into something new or something different.

Or generation. We're moving into a new paradigm. We're building systems that generate information. And with that comes new challenges. Here we have a graphic of some things. We used to have retrieval. Now we have tools. We used to have tasks. Now the systems are trying to figure out how to combine these tools together to do more complex tasks.

We're Where we used to have questions and answers, now we have intents and routes. We have the systems now trying to figure out how to solve some problems that it hasn't seen before, whereas before we had very defined problems. Things like that. So when it comes to building SDKs and frameworks to actually implement these multi-stage reasoning systems, it's a big challenge right now, right? There's a lot of different frameworks that are trying to tackle this at different, in different levels, right?

So when we look at it, there's a lot of compositional frameworks out there. Now, one that we're going to be focusing on in this course, and one of the early ones that came to the field that became really popular, When it came to generative AI is lang chain, right? So that's what we're gonna be talking about. And we also talk about it because Databricks has contributed and added a lot of integrations to the lane chain framework.

But we expect that there's going to be more and more frameworks as we go on and on. Right. Which kind of leads to there's a lot more frameworks out there. Right. Building AI systems require new tools because of this new paradigm. These compositional frameworks are becoming more popular, and in conjunction with langchain, other popular ones are things like LlamaIndex, KStack, and DSPY, or DSP, some people will call it that way. And then there's also things like agent libraries, like LangChainAgents, AutoGBT, right, AutoGen, and a whole bunch of others as well.

I expect this to explode. . . . . . . . . . . . This prompt engineering and templating, they brought in ideas of controlling the flow of those prompts and templates into these pipelines and workflows, as well as the idea of tools integrating your large language models with external systems. There are a lot of things that were inspired by LameChain and brought to the world.

to elevate language models to more than just text prediction tools, right? Now, when we look at building these compound AI systems and using link chain, in the world link chain we have things like prompts, which of those can Specific tasks or queries of a language model that we're trying to build. Like, how do we actually go and guide the model? So what's that prompt look like? We've already, we talked about it in another course, but that's very important in getting good performance.

Then there's the chain. So how do we connect these things together into to complete some tasks. So typically we have a whole bunch of different prompts that we combine together or tools. We have retrievers, which is very popular now with rag. Connecting our language model to external data stores, whether that's the internet, or that's a vector database, or whatever other information store that we have. And then we have tools, functionality, a resource that an agent can activate, such as APIs, database, function calls, things like that.

So really, these are some of the ideas that LaneChain brought to the world and a lot of other frameworks are also trying to solve it, but opinionated on actually how do we write the APIs and things like that. I like to think of the front-end software development world. There's so many frameworks out there of how to do the same thing, but everyone has different opinions on the conventions and the best way to go and do that.

So with that, there's other ones as well. So there's Lama index, right? So whereas link chain is really built with kind of more the idea of orchestration and managing complex tasks and decoupling them and integrating them with other components. Llama Index is more about that information retrieval and RAG system, right? So it's really about how do we structure and index data to make it easy for our LLMs to consume and look for, right? So it has components like models, prompts, indexing, querying, and agents as well, but it's really powerful case study.

It is really popular when it comes to indexing, storing, and querying, and building a great retrieval component to integrate with our large language models. Therefore, Lava Index. The way I remember it is Index, Database Index. Wait for me to remember it.

Another one that is worth mentioning is Haystack. Haystack's actually been around for quite longer than the other two. It's open source Python framework for building custom applications. And it also has tons of integrations and things like that as well.

But being out there for a little bit longer, the API is a little bit more stable and things like that, but it might not support things like agents and things like that. So it's really great for things like workflows and things like that. Right. Whereas.

Lang chain is moving towards those agents and things like that, right. Where we're giving that orchestration away. So different frameworks for different things that are there. Now, another one worth mentioning is when it comes to prompt engineering, a lot of people think it's like these templates.

that you write to get this output, right? The DSPY throws that out the window and looks at the idea of instead of us manually writing the prompts, could we go and build a framework or a system where the... library or the framework figures out what the best prompt is for you. So the idea DSPY is you write signature. What's the input output kind of signature that you want for your

system and then DSP will use teleprompters to optimize or compile those prompts, right? And then generate that for you to go and build the system, right? So there's a little bit higher learning curve with it, but it's also, it's really popular for people that are trying to move beyond just prompts, right?

So it's another popular framework worth looking into. And we have a lot of engineers at Databricks that do like DSPY. But when it comes to choosing libraries, things to think like features, right? Or do you want stability? Do you want? Control, you want integrations, all these libraries have different trade-offs with each of them. So looking into them and figuring out which one you like. Performance and scalability.

Performance is a tricky thing with a lot of these frameworks because a lot of them do abstract away the LLM. So when it comes to knowing how many tokens each of these calls are going to take, the latency and the performance, it could be difficult. to optimize the tokens that are being used there. So when it comes to performance and scalability, that might be one thing to consider when choosing one framework versus another, especially DSPY, where it's generating those prompts dynamically, right, then that's hard for us to go and control that.

But the idea is hopefully that gives us better performance. And then you have stability and complexity. Remember, we're only a couple years into the generative AI development movement and expect that there's going to be new frameworks. These APIs are going to change. So do understand that a lot of this is experimental and a lot of it is going to be changing very quickly.

With that, we talked about frameworks. We talked about ways that we can implement it. Let's talk about what Databricks offers to help you out with it. Now, when it comes to Databricks, right? On a platform, you're able to use whatever framework you want. That's why we talked about all of those frameworks just now. Now, when it comes to those framework connecting and building those individual tasks and components, we provide different things for that.

So, the first is you typically need an LLM if you're building generative AI. And one of those things inside of Databricks is the foundational models API. And what that is, it is a managed service for popular language models that are out there, right? So instead of you having to go and figure out how to go and deploy a lot of popular open source state-of-the-art models, think things like Llama3, Mextral, DBRX, all of these kinds of models.

The foundational model API and Databricks, we went out there and deployed them all already for you and we provide it as a paper token service that you can use, that you can get started very quickly. And we also support provision throughput for once you get into production and with your workload size, you can optimize it later.

Right, the foundational model API also supports. to external models as well. So you actually use it to connect to other models like AWS Bedrock models or Azure OpenAI GPT models, right? And it's useful because then it provides us this unified interface for deploying, governing and controlling AI models.

So not only does it make it easy for us to go and It also allows us to get from that point and go into production and provide a unified interface so that if we need to swap out models, we can easily do that as well. So that's one thing that we have. Now, we also have a model as well.

That model is called DBRX. It's a new open LLM by Databricks that we developed earlier this year, and it's our very own open source LLM. Now, DBRX is available in two different flavors. We have DBRX base, which is a pre-trained model. Now, if you're not familiar, base models are just

It's not going to go and do things like that. That's typically a fine-tuned model. And we also provide that as well. That would be DBRX Instruct, which is our fine-tuned model that's been trained to do various different tasks. It's built on DBRX and we designed it specifically to be good for enterprise tasks.

So when it comes to enterprise tasks, what are some of the things that we designed and optimized dbRx for? So in enterprise, we found that there's three really main things that our customers are concerned about. The first is language understanding. So being able to do RAG, right? When you think about RAG, what is it? It's look at this context, understand that context, align it to its own understanding of language, and then give me an answer.

So when we look at language understanding, that's one thing that we designed and optimized DVRx for. You can see here at the time when DVRx came out, it did really well in MMLU against other open source models at the time. The other one is programming. Very common. A lot of our customers are using models to drive internal assistance for coding and for software development. Or if you're doing things like text-to-SQL, this is also a very important metric. So, dbRx is also really good at programming.

And you can see here, it does really well comparatively to other open-source models as well. And then finally, we have reasoning. If we're going to be using it for orchestration, or for agent-based workflows, the model needs to be able to reason on the task and be able to look at observations and then reason on those observations to figure out what to do next.

And that was also another thing that we optimized for. So if you think about it, the ability to understand language, the ability to write software, and the ability to reason are the three things that we optimized DPRX for, because we thought that was very important for a lot of customers.

So, DBRX. Now finally, with that, we also have is, RAG is so popular out there, right? It's very common to go and build a external data store with a vector database. Databricks has that as well, and that is VectorSearch, right? So VectorSearch is our own implementation of a vector database, and it's built on top of the Databricks Intelligence Platform, meaning that

It's integrated with the platform, and it makes it really easy for you to go and implement a vector search index on your data inside of Unity Catalog, whether that is a delta table or a Unity Catalog volume. So it stores vector representations of your data plus metadata.

It integrates tightly with Lakehouse. It's fully managed, so you don't have to worry about scaling it. It's built for our production and you don't have to really worry about scaling and infrastructure for it. It is integrated with Unity Catalog, so it supports ACLs and we provide it. Once you set it up, you can access it via an API, whether that is a REST API or SDK that you can use.

We'll show an example of that in the demos later. Now other things to think about, Databricks is a major contributor of the MLflow project. So with that, we have a lot of integrations of MLflow inside the Databricks platform. So other things that we'll talk about in other courses are things like MLflow tracking, which is great for logging our chains and pipelines during development.

Models serving for building custom models and deploying our applications, MLflow evaluation, very useful when it comes to getting that iterative development cycle and feedback loop started, and then things like Lakehouse monitoring to go and monitor our applications in production.
		

## **Demo: Building Multi-stage Reasoning Chain in Databricks**

Summary

### In the demo, we will:

1. Create a vector store
2. Construct the first chain
3. Construct the second chain
4. Link the chains

### Overview

The demo presented a practical walkthrough of building multi-stage AI systems using Databricks and LangChain. While LangChain was the focus framework, other frameworks like Llama Index, AutoGPT, and AutoGen were mentioned as alternatives. The demonstration centered on creating a RAG (Retrieval-Augmented Generation) system that combines multiple components into sequential chains.

### Key Components

- **Prompts**: Created using LangChain's prompt templates to structure inputs in a reusable format
- **LLMs**: Connected to Databricks' DBRX instruct model through LangChain's integration
- **Retrievers**: Implemented Wikipedia retriever to search and retrieve information
- **Tools**: Used a YouTube search tool to find relevant video content
- **Chaining**: Connected components sequentially to build a multi-stage reasoning system

### Implementation Process

- **Environment Setup**: Installed required libraries and configured lab settings
- **Vector Store Creation**:
    - Created a Vector Search endpoint
    - Loaded Databricks AI Summit (DAS) talk data into tables
    - Generated embeddings and built an index for similarity search
- **First Chain**:
    - Combined a question input with a prompt template about Databricks
    - Processed through the LLM to get answers about Databricks topics
- **Second Chain**:
    - Used Vector Search to find relevant DAS talks
    
    Implemented YouTube search to find related videos
    
    - Formatted results into a user-friendly response
- **Multi-Stage System**:
    - Connected both chains to create a complete system
    - First chain answered questions about Databricks
    - Second chain augmented responses with relevant video content

### Practical Example

The demo showcased a working example that:

1. Answered a query about how machine learning models are stored in Unity Catalog
2. Enriched the response with links to relevant DAS talk videos on YouTube

Notes

### **Create a Vector Store**

```python
## Assign Vector Search endpoint by username
vs_endpoint_prefix = "vs_endpoint_"
vs_endpoint_name = vs_endpoint_prefix + str(get_fixed_integer(DA.unique_name("_")))
print(f"Assigned Vector Search endpoint name: {vs_endpoint_name}.")
```

```python
## Index table name
vs_index_table_fullname = f"{DA.catalog_name}.{DA.schema_name}.doc_embeddings"

## Store embeddings in vector store
## NOTE: we're using 'content' as the embedding column
create_vs_index(vs_endpoint_name, vs_index_table_fullname, vs_source_table_fullname, "document" )
```

### **Task 1: Build the First Chain (Vector Store Search)**

**Instructions:**

- Configure components for the first chain to perform a search using the Vector Store.
- Utilize the loaded dataset to generate prompts for Vector Store search queries.
- Set up retrieval to extract relevant product details based on the generated prompts and search results.

```python
from langchain.chains import create_retrieval_chain
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain.prompts import PromptTemplate
from langchain_databricks import ChatDatabricks, DatabricksVectorSearch

## Define the Databricks Chat model: llama-3
llm_llama = ChatDatabricks(endpoint="databricks-meta-llama-3-3-70b-instruct", max_tokens=1000)

## Define the prompt template for generating search queries
prompt_template_vs = PromptTemplate.from_template(
    """
    You are a documentation assistant. Based on the following context from a technical document, generate a concise summary or relevant content snippet for answering the user’s question.

    Write a response that is aligned with the tone and format of technical documentation and helps the user understand or resolve their query.

    Maximum 300 words.

    Use the following document snippet and context as example;

    <context>
    {context}
    </context>

    Question: {input}
    """
)

## Construct the RetrievalQA chain for Vector Store search
def get_retriever(persist_dir=None):
    vsc = VectorSearchClient(disable_notice=True)
    vs_index = vsc.get_index(vs_endpoint_name, vs_index_table_fullname)
    vectorstore = DatabricksVectorSearch(vs_index_table_fullname)
    return vectorstore.as_retriever(search_kwargs={"k": 3})

## Construct the chain for question-answering
question_answer_chain = create_stuff_documents_chain(llm_llama, prompt_template_vs)
chain1 = create_retrieval_chain(get_retriever(), question_answer_chain)

## Invoke the chain with an example query   
response = chain1.invoke({"input": "How do I create a Delta table?"})
print(response['answer'])
```

### **Task 2: Build the Second Chain (Optimization)**

**Instructions:**

- Define a second chain using `llama-3-70b-instruct`.
- Create a prompt to optimize the generated product description. For example:
    
    *"You are a marketing expert. Revise the product title and description to be SEO-friendly and more appealing to Databricks users."*
    
- Use `product_details` as the parameter to be passed into the prompt.
- Implement the chain and test it with a sample input.

```python
## Define the Databricks Chat model using llama-3-3-70b-instruct
llm_llama3 = ChatDatabricks(endpoint="databricks-meta-llama-3-3-70b-instruct", max_tokens=1000)

## Define the prompt template for refining documentation output
doc_optimization_prompt = PromptTemplate.from_template(
    """
    You are a marketing expert. Revise the product title and description to be SEO-friendly and more appealing to Databricks users.

    Maximum 100 words.

    Documentation snippet: {product_details}

    Return only the revised documentation content.

    """
)

from langchain_core.output_parsers import StrOutputParser

## Define chain 2
chain2 = doc_optimization_prompt | llm_llama3 | StrOutputParser()

## Test the chain
chain2.invoke({"product_details": "Query testing product with mobile app control"})
```

### **Task 3: Integrate Chains into a Multi-chain System**

**Instructions:**

- Use Databricks **`Llama Chat model`** for processing text inputs, which is defined above in the first task.
- Create a prompt template to generate an **`HTML page`** for displaying generated product details.
- Construct the **`Multi-Chain System`** by combining the outputs of the previous chains. **Important**: You will need to rename the output of the first chain and second chain while passing them to the next stage. This sequential chain should be as; **chain3 = chain1 > (`product_details`) > chain2 > `(optimized_product_details)` > prompt3**.
- Invoke the multi-chain system with the input data to generate the HTML page for the specified product.

```python
from langchain.schema.runnable import RunnablePassthrough, RunnableMap
from langchain_core.output_parsers import StrOutputParser
from IPython.display import display, HTML

## Define the prompt template for generating the HTML page
prompt_template_3 = PromptTemplate.from_template(
  """Create an HTML section for the following technical documentation snippet:
    
  Content: {optimized_doc}

  Return valid HTML (no head/body tags).
  """
)

## Construct the multi-chain system
chain3 = (
    chain1
    | RunnableMap({"product_details": lambda x: x["answer"]})
    | chain2
    | RunnableMap({"optimized_doc": lambda x: x})
    | prompt_template_3
    | llm_llama
    | StrOutputParser()
)

## Sample query
query = {"input": "How do I create a Delta table in Databricks?"}

output_html = chain3.invoke(query)

## Display the generated HTML output
display(HTML(output_html))
```

### **Task 4: Save the Chain to Model Registry in UC**

**Instructions:**

- Set the model registry to UC and use the model name defined.
- Log and register the final multi-chain system.
- To test the registered model, load the model back from model registry and query it using a sample query.

```python
from mlflow.models import infer_signature
import mlflow

## Set model registry to UC
mlflow.set_registry_uri("databricks-uc")
model_name = f"{DA.catalog_name}.{DA.schema_name}.multi_stage_doc_chain"

## Log the model
with mlflow.start_run(run_name="multi_stage_doc_chain") as run:
    signature = infer_signature(query, output_html)
    model_info = mlflow.langchain.log_model(
        chain3,
        loader_fn=get_retriever,
        artifact_path="chain",
        registered_model_name=model_name,
        input_example=query,
        signature=signature
    )

## Load and test the model
model_uri = f"models:/{model_name}/{model_info.registered_model_version}"
model = mlflow.langchain.load_model(model_uri)

output_html = model.invoke(query)
display(HTML(output_html))
```

Transcript

I'm going to jump in and talk about and build some of this. So let's actually go and build a multistage reasoning chain in Databricks. So in the demo, we're going to cover some components. So we're going to look at prompts. LLMs, retrievers, tools, and chaining, right? And then we're going to take all those ideas and start building a multi-stage chain. We're going to go and create a vector store, build our chain, build our second chain, and then we're going to talk about connecting those chains together, right?

And you remember, we can think of chains as intents and then connecting those together into a system, right? And in our case, we're going to be building this kind of rag-like system. So we just talked about multi-stage AI systems and talked about building multi-stage applications. So in this demo we're going to talk about building a multi-stage AI system.

Away from kind of high-level architecture and actually getting into it and writing some code. So in this stage, we're going to start building a multistage reasoning system using Databricks. In this case, we're going to be using LameChain as our framework of choice. But there are also other frameworks out there that I want everyone to know about. There's things like Llama Index.

AutoGPT, AutoGen, and tons of other projects out there that are gonna continue to come on to the field as this whole industry keeps growing. But we're gonna stick to LangChain here because it's been around there for a while and Databricks has already built a lot of support into LangChain with integrations with Databricks inside of the framework.

So that's what we're gonna use. In our demonstration, so in the main section of this demo, we're going to be building a multi-stage system. We're going to be building each of those components. We're going to build the prompt, the LLMs, the retriever, the tools, and then we're going to chain them together.

And then we're going to build a multi-stage chain to connect it together. And in this case, our example is going to be going and looking at YouTube videos. and then combine that together. So by the end of this demo, you should be able to identify a lane chain. Can you see stages and tasks that are not just LLMs. So the idea of these systems that go and talk to other components that are not just language models.

We're going to be talking about basic LLM. Chains to connect with prompts. And we'll be talking about tools to go and complete other tasks and look at how we combine them together. In this case, we're just gonna do a simple sequential chain. Let's go ahead and get started. The first thing is getting our requirements installed. So I've already ran this earlier today, but installing our libraries and then configuring the configurations for our lab environment. So making sure you always run these for your lab.

We run the demos in the labs, because this is needed to download all the packages, as well as any additional data sets and configuration settings for your environment. So that's out of the way. Let's go ahead and jump in. So this is the configuration settings it sets up. So it actually creates a catalog and some schemas for us that it uses in the lab part.

We'll come back to that in a bit. So let's jump into our component. We're building a couple of components. We're going to build a prompt component, a LLM component, a retriever, tool integration, and then we're going to create a chain to go and connect them together.

The first one is pretty straightforward. It's a prompt. It's a basic building block when we're looking at generative AI applications. It's pretty straightforward. It's the prompt or the input to our large language model and what that should look like.

Very common when it comes to prompts is prompt engineering, and with prompt engineering, prompt templates are the structure. Here we have an example of a prompt template. So, tell me about a genre, movie, which actor is one of the actors. And we have a placeholder for the genre and the actor. And then we can instantiate this prompt with a specific genre and actor when we go and use the object here.

So you can see here with romance and Brad Pitt. So here, tell me a romance movie, which actor is one of the actors. So really common practice is building a convention around how we go and capture these prompts that work really well, that we can share with our organization. In this case, LangChain provides things like the prompt template, then that we can reuse and share, as well as use as a piece to go and prepare our data or our input.

to go and pass through an LLM. That's our prompt. Now the next piece is the LLM itself. So you can think of the LLM as the compute project or the business logic that actually processes the prompt and there's different options. There's tons of different models out there.

I think everyone last year has been talking about all the different models that are out there from LLAMA. to open AI's models to Databricks is DBRX model and MPT and Lama three models that we have in our foundational models API. So in this case, we're gonna actually go and connect to one of the models that Databricks has and that model is gonna be DBRX instruct.

So here we're gonna bring in. The chat models component in link chain. We're going to bring in the chat Databricks. This actually allows link chain to talk to the Databricks endpoint. That's what we're doing here. And we're configuring the chat Databricks to go and connect to Databricks instruct.

And then now what we can do is we can go and send that data over there and get an output. So here's just an example of us sending, I believe, who is Brad Pitt to it. And then you can see here kind of the tokens that it generated out. So Brad Pitt is an American actor and film producer.

You can see the output there. So, we have our LLM configured. We have our prompt, our LLM. The next one we're gonna do is a retriever. In this case, instead of using a... Private Retriever, like we did in the last demo with Databricks VectorSearch. In this case, we're going to use a community-given retriever, and a common thing to retrieve against is online resources. In this case, Wikipedia. We're going to load in the Wikipedia retriever.

And you can see here, it's very easy to go and load because LangChain, the community has already contributed and built a retriever for Wikipedia. We can go and do that. And then we can use that to go and do a search for Brad Pitt. We have that. And then we're just returning one of the documents.

And you can see here, we have the article for Brad Pitt on Wikipedia here. We have a retriever. Finally, what is next? Next, we will have a tool. Tools are interesting. Retrievers are built to pull information. Databases and search systems that could collect a lot of data, tools can be used to invoke other functions, such as running code, writing math expressions, sending out emails, things like that. Now in this case, the tool that we're going to use is a tool that was built by the community to do a search on YouTube, so that's what we're doing here.

We're going to go and search YouTube, the YouTube search tool, and then, in this case, Brad Pitt movie trailer. And you can see here, it returns this link for YouTube videos that are related to this. So we can get some details on that here as well. So search for video person, comma separate. So this is if you want to know what the tool does, we can get descriptions of the tool here. So the description and then arguments. And this is something when it comes to link chain that they developed.

which is one of the ideas is how do we integrate LLMs with tools? And one of the things is, one is actually connecting the tool to the service, writing the code to make it happen, but the other also is defining that interface. What does it look like to work with a tool?

What can the tool do so that the LLM can then know how to use the tool? In this case, this tells us what the tool does, the LLM can understand that, and then the structure for the query. So, that's there. So, the description and the argument. So, we have our components. Now we can go and chain them together. So, this is an example of using LangChain to do a chain. In this case, the chain that we're doing is

prompt to the model, and then pulling the output, so just a sequential chain. So remember, if we looked at our prompt template again, earlier the prompt template was find me movies, romance movies with Brad Pitt in them, and then the LLM can process that.

So this is an example of that. So Brad Pitt has been in a few movies. But most noticeably is the curious case of Benjamin Button. You can see here an example of that. But there's no retrieval in this case. We're really just having two pieces, which is the prompt and the LLM.

So let's go and build a more complex chain. So let's go and do more other chains where we're going to go and connect to things like vector stores or something like that. So let's jump over to multistage. In this case, we're going to do something that's a little bit more complicated instead of using built-in tools and things like that. In this case, we're going to show an example of RAG, but in which we're actually going to connect to a vector search database endpoint.

That's what we're going to do here. We're going to go define our vector search endpoint. So this code here is just selecting a pre-built endpoint if it's already built in your environment or falling back to a backup. So in this case, it's found that we have vector search endpoint number three, what it's going to use.

Now that we have that endpoint, the next thing we're going to do is we're going to go and load data into that endpoint. Here is some code identifying our tables, das text, das embedding. We have a whole bunch of text data that's already been loaded up into

We're going to load into this table and then we're going to use that table to create an index on top of that's going to be used by the VectorSearch database. You can see here's some code to load the data and then we're going to go and... Overwrite it if it exists already. And then once we have that table created, we're gonna create an index on the DAS text data, and then that's gonna make it all good to go. So I ran this earlier, so it's all good to go, but it'll create these two tables.

So if we jump over here, we have the text table. So you can see here, this is all the DAS. Talks that happened last year and the titles and the abstract of those that we have. So, here's a sample set of that. And then what we did was we created an index on top of this inside of VectorSearch. So, you can see here our VectorSearch endpoint. You can see our index.

And if you look at this index actually points to this table here, and you can see this table is very similar to our text table, except instead of just title and abstract, we also now have these embedding sets. The VectorSearch database is using, or Databricks VectorSearch is using, to do that similarity search. So we have that there. Our table is ready to go. Now we can use that to go and do a query. Now to set up the query, we're going to go and create parts of our chain again.

We're going to create, we're going to load up our model, our tool. So this is our YouTube search tool, our model, and then we're going to go set up our. prompt template. So this one's a little bit different. Instead of the model asking about a movie, we're going to be asking about Databricks. So you are a Databricks expert. You have a question about Databricks. Try to give simple answers and be professional.

And then we pass through the question and then get some answers. So we define this chain as pass through the question, pass through the question here, and then our prompt template, then the model, then we get our output. So here's an example how machine learning models are stored in Unity Catalog, and then here you can see the answer.

Machine learning models in Databricks can be stored in Unity Catalog as MLflow model artifacts. So we have that, our first chain that we built. So this is chain number one and this chain is a combination of the question, the prompt template, the model, and then the output. So we're combining that into a component. And then the second chain here is we're going to use that information and we're going to augment that with another chain in which this chain, what we're going to do is we're going to use our vector search index.

And we're going to use that to grab titles of talks that were done at DAS and then find the YouTube video related to it. So that's what we're going to do here. Here's our vector search client. Our index that we defined earlier. The query we're gonna ask is how do I use Databricks SQL? And then we're gonna load in our Databricks vector search client. Here's our similarity search.

that's going on, and then our video search tool here, and then our prompt. So you will get a list of videos related to the user questions that are recorded at this, encourage the user to watch the videos, list the videos with YouTube links, and then we have that through here.

So here you can see we have this go through the prompt, videos. So here we're pulling in the videos from our YouTube videos. And then we pass it through the model, and then the model gives us the output. You can see that. I don't think we run it here. We don't see the output. We don't run it here. And then we're going to put that together to go and do a multi-chain, where we actually have two chains running together. So the first chain about the question, and then the second chain doing that video lookup.

So here, that's what we have. And you can see here machine learning models are part of the Lakehouse platform. And then you can also see here some code and then you can also see some related videos that we have that's received from the second chain. So you can see here how we can build up from a very simple application, build up the simple components, combine those components into complex systems or chains. Then we can even combine chains together into multi-stage chains or AI systems. That's what we have here.

Showing you that really quick of what it looks like and building on and using lane chain as an example of one of the frameworks and how those frameworks can make things a little bit. Easier.
		

# **Module 3: Agents and Cognitive Architectures**

## Learning Goals

In this module, you will learn to:

- Describe agents as major components of more advanced gen AI applications
- Define LLM agents
- Describe multi-agent and multi-model agents
- Explain the architecture of a common agent-based LLM workflow for a self-monitoring/autonomous gen AI application
- Use LLM agent plugins as tools for streamlining

## **Introduction to Agents**

Summary

What is an Agent?

An agent is an application that executes complex tasks using a language model to define and reason through a sequence of actions. Unlike non-agentic workflows where the order of operations is hard-coded, agents dynamically decide actions based on the task at hand. For example, when asked "Should I invest in NVIDIA stock?", an agent would independently decide to research current stock prices, financials, news, and sentiment before providing a recommendation.

### Core Components of Agent Systems

- **Task**: The user request that needs to be solved (e.g., "Tell me how to bake a cake")
- **LLM (Brain)**: The central reasoning engine that acts as the application logic, determining how to complete tasks
- **Tools**: External resources the agent uses to accomplish tasks (APIs

Notes

![image.png](Week%202%20Generative%20AI%20Application/image%207.png)

# What is an Agent?

![image.png](Week%202%20Generative%20AI%20Application/image%208.png)

## Core components of a typical agent system

- **Task**: User request through prompt to be solved.
- **LLM (Brain)**: Central coordination module that manages the core logic and behavioral characteristics of an agent. It is the "brain" of the agent.
- **Tools**: External resources that the agent uses to accomplish tasks.
- **Memory** and **planning** components for planning and executing the future actions.

# Pattern: ReAct (Reason + Act)

## Agent reasoning patterns

- Enables models to generate **verbal reasoning** traces and **actions**.
- Main states used in a ReAct agent are;
    - **Thought**: Reflect on the problem given and previous actions taken
    - **Act**: Choose the correct tool and input format to use.
    - **Observe**: Evaluate the result of the action and generate next thought.

# Pattern: Planning

## Agent reasoning patterns

- Agents must be able to dynamically adjust their goals and plans based on changing conditions.
- In real-world scenarios tasks have multiple sub-tasks that need to be orchestrated carefully.
- Tasks can be;
    - Single task
    - Sequential task
    - Graph task

# Pattern: Multi-agent Collaboration

## Agent reasoning patterns

- With complex tasks, it is difficult to scale the behavior a single agent.
- This pattern involves several agents **working collaboratively**, each handling different aspects of the task.
- Separating responsibilities to agents allows **modularization**.
- We can define agents **specialized** in solving specific problems.
- Each agent can **use the same or different (e.g. fine-tuned) LLMs** for their expert task.

# Tools to Build Agents`

## Notable tools and frameworks for building agents

- **LangChain Agents**: It provides a structure for building agents that can use tools to interact with the world
- **AutoGPT**: Provides tools to build AI agents.
- **OpenAI Function Calling**: Model is called with a set of functions defined in user query. The model can choose to call one or more functions.
- **AutoGen**: A framework that enables applications with multiple agents that can communicate with each other.
- 😊 **Transformers Agents**: Provides a natural language API for interacting with transformers.

![image.png](Week%202%20Generative%20AI%20Application/image%209.png)

# Multi-modal Models:

- Models with inputs or outputs that include data types beyond text.
- Common data types include image, audio, and video.

![image.png](Week%202%20Generative%20AI%20Application/image%2010.png)

# This area is actively being explored.

## Multi-Modal Retrieval

- Each modality has its own challenges
- Approaches to deal with storing different modalities
    - Embed all modalities in the same vector space (e.g. CLIP)
    - Use one modality as the main and adopt the rest accordingly
    - Embed each modality separately

## Multi-Modal Generator

- Emerging **Multi-modal LLMs (MLLMs)** such as GPT-4V(ision) enables generating response in multiple formats.
- Example: Generating a story with images.

Transcript

Our agents. So if you think about it, we can use non-agentic and agentic workflows as an example. So far, for a lot of things that we've done in the software industry, everything is non-agentic. We have a workflow. That workflow is defined into a set of stages or tasks, like we did in the last...

module. We talked about the different intents that we go to build into chains, and we can connect those chains together into systems, right? And that's how we go and complete some type of objective, right? And with generative AI, we can then implement some of these tasks using an LLM.

But really, at the end, we're deciding the order of operations, right? For example, if I'm doing, should I invest in NVIDIA stock? We start with the user prompt, right? And then with the user prompt, we kind of process that, and we determine some actions to do, right?

That's hard-coded, some actions that we will do after that, and then the final output, right? And we might go and do. And some of these actions might be LLM-based. Right or not, but the really the idea here is the branching and the control logic of the order of operations is defined by us. Now in an agentic workflow, things change a little bit. So if I go and say, should I invest in Nvidia stock?

Right. In this case, we have the prompt and the agent might go and figure that out. So instead of going to the Internet to go and search about that or to go and call an API to pull up NVIDIA stock information or throw that into a notebook to go and research and process that and look at a trend.

That can all be decided and designed and executed from the agent to go and figure that out on its own. So the agent does the research, writes the draft, figures out how to go and do that, and does it all on its own. in an agentic workflow. It's really deciding these actions and looking at the results of those actions to decide what goes next. Whereas in a non-agentic workflow, we define this step and this step. So you can see here, this is now becoming a little less determinate.

That's one of the big problems with a lot of the frameworks is because a lot of frameworks are designed to deal with determinate workloads whereas here when we have the agent deciding what to do next, well that's no longer determinate. It might end up in a loop.

It might go and branch. It might go and do different things on its own and that makes it really challenging to go and build a framework around. So anyway, that's continuing the topic from the last section. But anyway, let's go and continue with agents. Non-agentic and agentic workflows. So what is an agent, right? So really when we look at an agent, it's an application that can execute complex tasks by using a language model.

to define a sequence of actions to take, right? To reason on that task, right? For example, tell me how to bake a cake, right? And then the agent will be able, based on what it knows about baking a cake, it's gonna give us these set of steps or a recipe.

So far, we've discussed compound AI systems with hard-coded calls, external tools, and service. Agents replace that hard-coded sequence of actions with query-dependent sequences that can be chosen dynamically. So these LLMs are now going to be doing some planning. They're going to be remembering where they are in that execution path. And in order to execute some of those things, they're going to use tools. That's really what we have. We have this kind of idea of agent acting like a human, right, emulating a human to go and do this task on its own.

So what are some core components of a typical agentic or agent-based

We have a task, what we're actually asking it to go and do. We then have the LLM, which is acting as the reasoning engine or the brain. So I like to think instead of traditional software, we have application code, we now have an LLM acting as logic code, right?

It goes and figures out at a high level how to complete this task. So it acts as the brain. Right, we have tools. So the LLM needs to go interact with systems. It might need to go out there and pull data from a database. It might need to go do an API call to go and send out an email or something like that. So it needs tools.

That's there. And then it needs memory and planning. It needs to be able to define how it's going to plan those tasks and figure out how to execute it. That's its operating procedure. In our world, we have practices and operational Processes, right? Think about planning as like, what is its operational practice and processes? And then the memory is task management, project management, right? How does it keep track of everything that it's done, right? So far, so it actually can get towards completing the task, right?

Cause there's a lot of subtasks that it might have to go and do on its own. So an example agent, let's talk about that example that we talked about with should I invest in NVIDIA stock? So in this case, a hypothetical financial advisor agent where it acts like a financial advisor, right? Some subtests it might need to do, might need to decide what actions are needed in order these actions should be done.

It might need to go and look at what the current stock price is, what the latest financials. What's the latest news about the company? What's the sentiment about it? So an agentic workflow might go and process a task, might use an LLM to understand the request, okay, to go and figure out what do I need to do to figure out it's the right time to invest in video stock.

It might decide that it needs to go and collect some data. So it goes out there, collects some financials, stock price, news articles. And then it might do some data analysis on that data. So it might analyze and do some sentiment analysis. Then once it's done with that, it'll generate its output to answer our question.

So use that to synthesize information into a coherent report that we can then use to go and make our decision on. Right? For example. Right? So that's an example of that. So how does it actually do all this? How does an agent decide which actions to take?

So let's go into details of how does the agent think and how do we go and provide that into an LLM so that we can build these agentic systems. So there's agent reasoning, right? One thing that we found with LLMs is that they have the ability not only to generate or be creative, but they also have the ability to reason and observe.

to give it so that the model can act like an agent. So we'll be talking about React, we'll be talking about tool use, we'll talk about planning, and then we'll talk about multi-agent collaboration, which is becoming more popular this year. So the first pattern is REACT, which stands for Reason, Act. If you look at Reason, Act, the idea here is the model can reason on things, it can act on things. So for example here, we might have some questions like aside from Apple Remote, what other device can control the program Apple Remote was originally designed to interact with?

A standard question could be iPod. But a reasoning action could be, let's think step by step. Apple wrote, was originally designed to interact with Apple TV. Apple TV can control by iPhone, iPad, and iPod touch. So the answer is iPhone, iPad, and iPod touch, right? So it's reasoning.

That not only is it the remote, but it's also these things, right? We could also have action, right, where it goes and acts on something. So it goes out and searches the internet for the answer, right? So Apple remote is remote control introduced, right?

It can go and search front row and do some of those things. So the idea is how do we go and combine both of these things, right? The ability for it to reason on some output and the ability for it to go decide to make an action to go and get It enables the model to generate verbal reasoning, traces, and actions. The main stage used in React agents are thought, reflect on the problem given, and the previous actions taken.

It has completed the original task that we asked it to go and do. That's the reason action loop. Now, we talk about actions, right? And part of that is we might want to give it access to other things, right? Sometimes the model on its own with its internal knowledge just isn't enough to solve the problem, right?

It needs to go to the internet. It needs to go to our internal data stores. It might need to go and do some actions to go and do some API calls. So that's where we talk about connecting our LLM and giving it access to tools. Or integrations to other systems, right? So agents interact with external tools and APIs to perform specific tasks, right? Examples of tools are things like research and search tools for the internet and search engines, image generation tools to generate images to complete those tasks if we wanted to draw.

Document retrieval for grabbing information from our data stores, and then code generation if we wanted to go and write software and code or use software and code to do some tasks, right? So the agent's reasoning skills decide which tools it uses and how and when to use them, right?

But depending on what tools we give it also controls what it can and can't do. The next is planning, so reasoning patterns. How do we want it to actually go and complete those tasks? So agents must be able to dynamically adjust their goals and plans based on changing conditions. So based on those observations that it gets during the reason-action loop, it needs to be able to branch and decide different avenues to go and explore.

So in real-world scenarios, real tasks have a lot of subtasks. Sometimes those need to be orchestrated for yourself, right? You might have to go and manage that task, or if you're a manager, you might need to distribute that task to other people to go and get that information back, right? So tasks can be single tasks, can be sequential, can be graph-related, especially when it becomes more complex and things like that.

So here we have an example of a query to have them generate an image that is a combination of this basketball player slam dunking a basketball and this kid riding a scooter, right? And you can see based in here it did some images by doing some image detection. And then once it got the image detection, it used another model to combine the pose, the extracted pose from one image into the style of another image to generate this output image. So you can see there, it reasoned against that, decided it needed to do these things first to be able to do this next thing, and then eventually get to the result that we wanted.

That's an example of that planning capability. What about having an LLM talk to a non-

Another LLM, or what we call multi-agent collaboration. And what we've actually seen is, in research, we can achieve really great things right here. I think one of the early examples of this is ChatDev. In which what they did was, they created a CEO LLM that then hired other LLMs to act as a partner.

different people in a software engineering team, like a testing, coding developer, documentation team, and things like that. And what they found is this allows us to scale to more complex tasks. And this pattern involves several agents working collaborative together to handle different aspects.

And each of those LLMs can then focus on that single task. And what we find is that helps improve the performance of it. There's also some research out there that has shown, especially when it comes to software development, that if you use an LLM to judge the output of an LLM and work in this, I think if you remember partner pair programming, right?

In school, one that writes the code, one that evaluates the code. And if you do multiple cycles of this, you can achieve state-of-the-art performance with less powerful models. It's actually really cool research. But anyways, Separating Responsive Agents allows us modularization, allows the agents to specialize, and this helps us fine-tune and get better performance out of our system. So, what are some tools for building agents and these type of applications?

All right, and this is where there's a lot of excitement and there's a lot of challenges. And this year I'm seeing a lot going on with that. All right, so tools to build agents. So some notable tools and frameworks, right? There's link chain agents, of course, right?

It provides a structure for building agents that can use tools and interact with the world. Right, AutoGBT is a really popular one. It was based off chat dev and it's really the idea of building agents or an LLM that controls other LLMs. Right, so it's a really popular project out there to go and build that kind of system.

OpenAI function calling, where a model is called with a set of functions defined in user query. That model can then choose to go and call one of those functions. So very similar to link chain agents, except it's an OpenAI way of doing it. There's also AutoGen, which is a framework about working with multiple agents, so defining different agents, their responsibilities, and then creating a graph structure of how these agents can talk together. And then we also have Hugging Face Transformer Agents, which is providing a natural language API for interacting with those transformers.

But really, there's a lot of development, and this is really where the challenge is when it comes to generative AI, is how do I build a framework and SDK around these systems that are non-deterministic, that might not always be able to handle complex tasks,

It might need the help of a human here and there. So there's really, we can't really get full autonomy on it. So there needs to be this human in the loop. How do you go and build a framework and SDK around there? But this is a snapshot of some of the popular ones today.

So really, it's leading to a landscape of tools and frameworks, some that are open source, and really we like to break it up. There's open source and proprietary when it comes to the framework, and then it comes to guided to unguided. So how much more do we want to manage the control of the flow, right, versus how much autonomy do we want, right, with auto-GBT kind of being the more autonomous open source, right, and lane chain being more guided.

So, with that, let's go ahead and talk about a simple agent with LameChain. In this case, we've defined a couple of tools. Remember the agent? We have LLM. We need to give it tools. And then with that, we can let the agent go out and do its thing. So in this case, we might go and build an application to go and deal with some weather information. So we give it some information. So here we define two tools, a tool to calculate

circle circumference, given its radius, and then a tool here that does some retrieval that goes out and retrieves some weather information, right? And then with that, we can then go and give that as tools to the agent, right? So you can see here, we've defined the LLM that we want to use, or the brain, in this case, OpenAI LLM, and then we registered the two tools that we created.

And then we give those tools to the agent and initialize the agent with those tools, right? And then it can go out and then do the thing, right? And I'll show this in the demo later. So really simple and straightforward, but then there's a lot of challenges here.

What happens if the agent can't figure it out? Those kinds of things, right? So there's a lot of development here and figuring out what's the right way to structure the APIs and things like that. Okay, so that's cool. We can go and work with that. Now what about multi-modal AI? So there's a lot of talk about AIs that are not only text-based but are also image, vision-based, right, and audio-based that you can talk to, that can see the world and interact more than just

via text or digital. Multimodal 8i are models that go beyond text. They can go and look at images and tons of other things. Common today is image, audio, video kind of information or multimodal LLMs. And these are current kind of state-of-the-art active models that are being developed, right? Multi-modal retrieval, where the models can understand more than just text, they can understand images and text, right? There's a lot of challenges when it comes to each modality.

There's a lot of development right now in creating embedding models and things that can speak to that. The clip is a popular one for scanning across text and image data and things like that. And then we also have multi-modal generators, models that not only can understand inputs in image and text, but also can generate in image and text as well, so really the input side and the output side, so doing both.

So multi-modal architectures, a sample of a couple of them. So how does it kind of work? So when it looks to multi-modal, if we're trying to build something like that, we typically have to go and process our information before we can use it. So there's a lot of this preprocessing that we might do.

So that can be a set of images and text that we go and. As the input into our multimodal LLM, you go and generate images and responses. You actually get to go and do this a little bit in your lab. But the key piece here is really these embedding models that are able to map between the image domain and the text domain.

So that when we do a search, we can pull images and text that are related. and then a model that understands images and text
		

## **Demo: Agent Design in Databricks**

Summary

### Overview

This demonstration focused on building autonomous AI agents in Databricks using LangChain. Unlike multi-stage AI systems that require manual stitching of components, agents leverage LLMs' reasoning capabilities to autonomously plan and execute tasks using tools. Two agents were built: Brixio (using internet tools) and DataQueo (analyzing data).

### Agent Architecture

- **Components**: Every agent consists of a "brain" (LLM) and tools
- **Brain**: Uses Databricks DBRX model as the reasoning engine
- **Tools**: Each agent has access to specific tools based on its purpose
- **Reasoning Logic**: Implements a reason-action loop with a structured prompt template
- **Security Consideration**: Only provide tools that the agent needs, not everything

### Brixio Agent Demo

- **Purpose**: Internet search and multimedia interaction
- **Tools Provided**: Wikipedia API, YouTube search, DuckDuckGo search, Python REPL
- **Demo Task**: Recommend a movie for rainy weather, find trailer, collect movie data, create visualization
- **Execution**: Successfully searched for information, found a trailer, created a bar chart of ratings, and delivered a joke
- **Implementation**: Used LangChain's React agent with a structured reasoning format

### DataQueo Agent Demo

- **Purpose**: Data analysis on dataframes
- **Tools**: Direct access to Pandas dataframe (Spotify dataset)
- **Demo Tasks**:
    - Identify the artist of the most popular country song
    - Count total rows in the dataset
- **Implementation**: Utilized LangChain's specialized DataFrameAgent
- **Performance**: Showed variable success with more complex queries, highlighting both capabilities and limitations

Frameworks and Future Direction

- LangChain provides the primary framework for building these agents
- Other frameworks mentioned: AutoGen, AutoGPT
- The industry is moving toward more complex cognitive architectures with autonomous reasoning capabilities
- These frameworks aim to give control to LLMs while providing appropriate tools and constraints

### Action Items

- [ ]  Experiment with different tools to enhance agent capabilities
- [ ]  Consider security implications when designing which tools to provide to agents
- [ ]  Test alternative agent frameworks like AutoGen and AutoGPT

Notes

![image.png](Week%202%20Generative%20AI%20Application/image%2011.png)

![image.png](Week%202%20Generative%20AI%20Application/image%2012.png)

![image.png](Week%202%20Generative%20AI%20Application/image%2013.png)

![image.png](Week%202%20Generative%20AI%20Application/image%2014.png)

![image.png](Week%202%20Generative%20AI%20Application/image%2015.png)

![image.png](Week%202%20Generative%20AI%20Application/image%2016.png)

![image.png](Week%202%20Generative%20AI%20Application/image%2017.png)

![image.png](Week%202%20Generative%20AI%20Application/image%2018.png)

Transcript

So with that, let's go and jump into a demo. Talk about agent design in Databricks, right? We're going to be building an agent. We're building two agents. We're going to build one agent that uses a couple of tools to go and do something out there called a Brixio.

And then we're going to create a second agent. And instead of using kind of external tools, in this case, we're going to give it some context. such as our own data set, something like that, and have it do a little bit of data science on that. So we just talked about agents, talked about multimodal, and where we think the industry is going to go when it comes to...

more complex cognitive architectures beyond just workflows and tasks. And that's agents and really leveraging that reasoning capability of the model. So what we're going to do now is we're going to jump into and do a demo. And unlike kind of the multi-stage AI system where we're manually stitching things together and controlling everything, the idea with agents is can we build the same system but in an autonomous way? Give you the control over to the LLM.

To go and make those decisions, plan, and figure out what tools to use to go and complete the task. That's what we're going to do here. Now, by the end of this demo, we should be able to understand how to build a semi-automated system with LLM agents to perform internet searches and datasets using LangChain.

We're going to use tools for the tasks achieved, so helping the agents use those tools, explore LinkedChain's built-in agents or workflows, and then talk about how we can also give agents a Pandas DataFrame to do things like data sign. So in order to do that, we're going to be actually creating two agents. We're going to be creating one agent that named Brickso that interacts with the Internet, does some Internet search, and then we're going to create another agent called.

I believe DataQueue, or DataQueo, and DataQueo is going to look at DataFrame and analyze that for it. All right, so I ran this earlier, but if you're ever working with this, remember to run the requirements in the classroom setups to make sure we have the libraries and the configurations in place.

And once that we have that, we can then start our agent. With agents, we have tools and we have the brain. So you can think of it, if you come from the software world, the brain now acts as your application and the tools acts as all the integrations your application is connected to.

So in this case, we need a brain for our agent, which is typically gonna be a large language model. So we need to go and define that large language model we're gonna use. So here, we're using link chain to load up a chat model. In this case, Databricks is chat model and we're using Databricks DBRX in this case.

There's our chat model, so pretty straightforward. And the next one that we have is the tools that we're going to give our agents. So depending on the task or what we want the agent to do, this is where we want to define the tool. Now another thing when I'm looking at tools is also what tools make sense from a security standpoint too. Do we sometimes it's better to only give a limited subset or only tools that it needs. I wouldn't try to give it tools to everything.

So in this case, we give it a couple tools. We give it access to, we load up a couple built-in ones. We give it access to the Wikipedia API. We give it access to YouTube search, as well as DuckDuckGo search. And then we're going to go and also give it access to the Python REPL environment, so it can go and run Python code. And we go and define that tool here. So here's the name, Python REPL, a description, and then the function that it goes and runs.

And then we go and define that as a tool set. So here we provide through Wikipedia, YouTube, Search, and Python REPL environment. So there's our tools. We then define our planning logic. So how do we want the LLM to go and think and reason against all these

In this case, we're doing what we call the reason-action loop. We're defining a prompt template for that. Answer the following questions as best as you can. You have the following tools. You pass through the tools, and then use the following format. Here's our question, the thought, the input question you should answer.

You should always think about what to do. And then the tools. Action takes should be one of the tools. Action input to the tool, and then the result of the action and thought. So final answer when we get there, and then begin. So we pass you the question and the bot, which is the Agent Scratchpad. So this is the structure to go and create an agent.

We provide that as a prompt. Now we can go ahead and create the agent with that prompt. So here we're pulling in LangChain agents, pulling in the agent executor. It's a React agent. We pass through the model, the tools, and the starting prompt. And then we start the execution. So here's Brixio and just initializing the agent, the tools, verbosity of it, and then we can invoke it a question. So here we go to invoke a question.

What would be a nice movie to watch in rainy weather? Follow these steps. First, decide which movie would you recommend. Second, show me the trailer video of the movie you suggest. And then next, collect data about the movie using a search tool. Draw a bar chart using Python libraries if you can't find the latest data.

Use some dummy data to show your abilities to learners. Don't use this for Python. And then finally tell a funny joke about agents. So you can see here, the agent goes out and starts processing. So we'll look at the previous and then we'll run it again and see what happens. So you can see here.

It recommends this movie, so this is going straight from the LLM. It then goes and does a YouTube search to go and grab a trailer about it. Once it's done with that, it now says, okay, I need to go and collect some data about the movie. And here you can see it decides that it goes to Python to create a bar chart. And then finally, it'll tell a funny joke. Why don't secret agents like to play cricket? Because they don't like to be stumped.

Funny. And then finally, I would recommend Shawshank Redemption. Here's a movie trailer. Here's a bar chart showing the ratings and some things like that. So you can see here, the agent going through and completing the task. So let's run it again and we can see it live.

I'm going to run it again. And you see here, it's going through and doing those tasks. You can see here live as it goes step-by-step through each of these tasks. It might take a little while to go and do. You can see here, mostly the search is what took the longest part. But once it got the search down, everything else it was able to do really quickly because it was local. So there you go. Example of that. That's Brixio. What about Data Queue?

So DataKeo is going to be another agent. Now, because this agent, we want to go and have it process a DataFrame, we're going to first define that DataFrame. So we're loading that data set. In this case, we're loading the Spotify data set. as a data frame. Then we're going to go and define the brains and tools again. The same brain, we're still going to use dvrx instruct here. Our prefix here, input should be sanitized by removing backticks.

Some things there. And then we're going to use inside BlinkChain. There is a special agent called a DataFrameAgent. That's what we're going to do here. So we're going to use that, pass through our model, our DataFrame, and then we can then talk to the model.

So here we go. We have our agent. We're going to go talk to the agent, invoke, what is the artist name of the most popular country song? And you can see here, it goes through. To answer the question, I need to find a row with the highest popularity value, where the track genre is country, then I'll.

Extract the artist's name from that row. So here it goes into Python, does some calculations to go and find the country. Seems there's no country provided in the dataset. In this case, it isn't able to answer the question. We can go and try to run it again.

So in this case, we can see it's struggling to get the concept idea of the genre country. You can see that it's struggling with that and sometimes it'll work and sometimes it won't. We'll run it again.

Yeah, so in this case it's unable to figure it out.

Okay, in this case it was able to. So here the artist's name in this popular country song, artist's name in this popular country song is Zach Bryant. It's sorted by popularity and then grabbed that. You can see here it's able to figure it out. So let's look at another example. In this case, what's the total number of rows? Pretty straightforward. And you can see here it goes through the data frame and it just looks at the shape of the data frame and looks at the rows.

So pretty straightforward here as well. So here you can see instead of us having to go and control all the components to find the interface for all the components, the idea with agents is instead we define tools and APIs and interfaces. And we let the language model reason across those tools against the task and figure out how to go and solve that problem instead. And sometimes it works and sometimes it doesn't. But that's one of the cool things that is new when it comes to

LLMs is this reasoning capability. And how do we go and build it? A SDK and a framework around this. So in this case, we showed LangChain's approach to this, but there's also a lot of other frameworks and things that are trying to tackle this more autonomous approach.

Things like AutoGen, I think AutoGPT. There's a lot of projects that are trying to go and tackle this problem of giving the control over to the LLMs.