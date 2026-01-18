# LIVE: AI Evaluation for LLMs and RAG Systems

Summary

### Introduction to AI Evaluation

The session focused on evaluation methods for AI systems, particularly LLMs and RAG systems. Evaluation is crucial to ensure models behave as expected, provide good value relative to cost, and produce high-quality natural language outputs. The fundamental question guiding evaluation is: "Is the AI system working?"

### RAG System Architecture and Evaluation Approaches

RAG systems consist of multiple components including data (documents, user questions, generated answers), models (for embedding and generation), and connecting elements (vector stores, UIs). Evaluation can be approached at two levels:

- System-level evaluation: Assessing the entire system's performance and user satisfaction
- Component-level evaluation: Evaluating individual parts to optimize each separately

This modular approach allows for targeted improvements and better troubleshooting when issues arise.

### Data Quality and Security

Several key aspects of data quality were highlighted:

- **Legality**: Ensuring proper rights to use data for training or serving
- **Harmful content**: Filtering out biased or harmful content in both inputs and outputs
- **Truthfulness**: Verifying factual accuracy of information
- **Security**: Preventing information leakage

Implementing guardrails at both input and output stages is recommended to filter inappropriate content. This provides dual benefits - protecting users and potentially reducing costs by avoiding unnecessary LLM calls.

### DASF Framework and Databricks Security

The Data AI Security Framework (DASF) whitepaper from Databricks outlines 12 system components typically used in generative AI applications, with recommendations for securing each component. The framework maps these components to Databricks features:

- Catalog and Model Management → Unity Catalog
- Evaluation → MLflow, Lakehouse monitoring
- Operations and Platform → Databricks platform security features

### LLM Evaluation Techniques and Metrics

Unlike traditional ML models with clear numerical outputs, LLMs generate natural language, making evaluation more complex. Key metrics include:

- **Perplexity**: Measures how confident the model is when predicting the next token
- **Toxicity**: Evaluates whether outputs contain harmful language
- **Task-specific metrics**:
    - ROUGE (for summarization)
    - BLEU (for translation)
    - Both compare LLM output with reference text by measuring word overlap

When reference data isn't available, "LLM as a judge" can be used - employing another LLM to evaluate outputs on a numerical scale. While this approach has limitations, it converts natural language evaluation into trackable metrics.

### System Performance Monitoring

Beyond output quality, monitoring system performance is essential:

- Latency and throughput
- Cost per query
- User engagement metrics (time spent with chatbot, clicking provided links)
- Response length (brevity)

MLflow provides tools for implementing custom metrics and traces to monitor these aspects of system performance.

### Action Items

- [ ]  Review the DASF whitepaper for comprehensive security framework
- [ ]  Implement guardrails to filter inappropriate inputs and outputs
- [ ]  Use MLflow to create custom metrics for LLM evaluation
- [ ]  Consider implementing "LLM as judge" for reference-free evaluation
- [ ]  Monitor multiple metrics rather than relying on a single measurement

Notes

![image.png](LIVE%20AI%20Evaluation%20for%20LLMs%20and%20RAG%20Systems/image.png)

![image.png](LIVE%20AI%20Evaluation%20for%20LLMs%20and%20RAG%20Systems/image%201.png)

![image.png](LIVE%20AI%20Evaluation%20for%20LLMs%20and%20RAG%20Systems/image%202.png)

DASF whitepaper: https://www.databricks.com/resources/whitepaper/databricks-ai-security-framework-dasf

![image.png](LIVE%20AI%20Evaluation%20for%20LLMs%20and%20RAG%20Systems/image%203.png)

![image.png](LIVE%20AI%20Evaluation%20for%20LLMs%20and%20RAG%20Systems/image%204.png)

Transcript

I think I just mentioned it and I saw questions coming into the chat. So feel free to ask questions as we go. I'll go through the lecture slides for the next hour. I'm going to try to keep an eye on the chat as much as possible in case you have kind of questions around the topics that we will bring on. So first over here.

Let's have an introduction on this topic, since the big module over here is around evaluation. To kind of get maybe our mindsets and get into the right context, let's build the slide. And we can ask ourselves, why evaluate? So there's quite a couple of reasons for that. You can see kind of all the construction around the question. Also knowing kind of classic, I would say classic problem of...

Machine learning, you're building a model, you're deploying it, you're going to be using it. You would like to know if it's behaving as expected. You would like to know, especially with LLMs and things like that, that are a bit... Bigger types of models are maybe more expensive to run. You want to know if you're getting a good benefit of it, especially in proportion to the cost, which is another thing that you might want to keep track.

It's not really like that, usually it's going to be things in natural language, so you're going to have some chatbots, some help. Some summarization, whatever kind of tasks we want to do with it. The output is going to be in natural language, which means there's a lot of variations around that.

It has been edited to include proper punctuation. All of these questions as a whole, that's what we were going to try to look into in this module. So the big question that kind of groups that overall is something like is the AI system working? That's kind of the general thing that we'll try to figure out and maybe track over time as well.

If we wanted to especially monitor things for time later on, especially in production. So, here we have an example of a RAG system that we've already normally covered in the previous sessions, I think in the very first session. It was already introduced. We had a bit of an experiment with that. So here we have the summary of the architecture of this RAG. And we can see that there's different components that need to connect.

And these components are different in nature. So we have a couple of data components over here. So that would be maybe the content of the documents, the content of the user questions, or the content over here generated. by the whole system, in this case by the generation model at the end of the chain. But we've got also other components in order to

I work with the documents over here to embed the documents, to index them. We need to use a model to understand the question of the user. And also to retrieve the correct document, we need to embed it as well. And then from these documents, we need to generate the answer.

There's also the model component over here. That's going to come into play. And then you've got mixed into that as well. So, like between the data and the models that are going to be the main pieces of the puzzle, you've got a bit of glue essentially to make everything.

Everything fits together. So you've got things like the vector store itself, so the vector search feature over here, for example, that's going to be the one actually retrieving the documents, running things like approximate nearest neighbors and so on.

You're going to have maybe something user facing like a UI, maybe some extra tooling, maybe some other features that are going to come in to again kind of glue this whole system together. just as many pieces, let's say, of the full puzzle that will have an impact on the whole system, so that we will need to evaluate.

So how do you deal with this kind of system? The idea is that essentially there are two levels to look at this. One is over here, system as a whole. We'll get back to that in some part of the slide. And what we're going to do as well is look at the individual components. Essentially, every time there's one step that needs to happen.

We could look at the quality and maybe performance and cost of that step. And then we want to also make sure to monitor the system as a whole. So if we think about some of the questions from earlier in the intro slide. There were things like, are the users generally happy? So that would be maybe worth monitoring. That would kind of fall in the system as a whole. And then things like cost and latency and things like this.

These are things that probably you would be better off tracking at the component level, and with the modularity, you can replace and optimize each part individually. So, that being said, there are, or essentially that being said, yeah, in the following event of what we just said.

And there's different types of components, the two biggest ones being the data and the models. So the data itself, even just on that, there's a couple of challenges over here. I think that we might want to be wondering about. So, that is going to come in at several places in our work. So, first of all, there's going to be the LLM training. So, sometimes...

That might be kind of out of your hand, or maybe you might do fine-tuning, or maybe you might do training from scratch, which I suppose is fairly rare. Maybe you might do things like fine-tuning, in which case you would also have... in the whole performance from the end result. So we're going to find, for example, over here, what we had in the previous graph, so the contextual data.

So the documents, essentially, that we're going to retrieve in order to power our RAG, so we should make sure that they are of good quality, that they have actually the answer in them. I hope that the answer is correct and so on, and the other place over here where data was coming in, even in our kind of complete system without even zooming into the LLM itself.

There was the input, so that's kind of the user questions, and the output of the model, so that's the generated answer. Again, we want to make sure over here that things are... There are different ways in which things might go wrong. Let's see, or at least it might be difficult. Oh, am I stuck? I see in the chat. Let's see. I see my own video stream. All right.

I'll try to restart my stream.

Let's change the screen share also.

OK, I just turned off and on my camera and my sound. I hope maybe it's better. I see some thumbs up, so maybe other people see me. In that case, that might be a local problem. OK, so moving on over here. So with the data itself, there's different ways in which things could go wrong. Or at least you should be.

Legality. So making sure essentially that we are using data either for training the model or to serving maybe It's part of the RAG or coming in at maybe other points if we build a system that would be more complicated than a RAG. Essentially, do we have the right...

to use the data for this purpose. Usually it's not something, you know, kind of research level and so on, scientific level. It's not usually the thing that's foremost in mind. But especially like in production cases, when you're going to be working as an enterprise, that's something very well worth being careful about and keeping an eye out, and that might actually affect.

So what you will be able to use or not, so that will affect, maybe sometimes there are some data sets that will be out of question for using, so that might affect the overall quality of the results. One thing that we might look for also in the data is harmful behavior. So that might be actually we have also...

I'm going over here. I'm going to maybe group these things over here. So essentially, that's another couple of things that could be wrong or that could go wrong with the data. Data that might be biased.

Let's say in some ways that might be harmful to the user. So here, harmful user behavior. Usually, it's the example. So I just wrote back one slide to go back to the first part.

Yeah, that might be usually we think about it more on the kind of input-output of the data. So either you're feeding your model with data that has these biases or that has these instructions maybe that are going to end up being harmful. So that's one level where you could track and try to assess and limit this kind of behavior. So I would say that works kind of similarly for her.

harmful and biased types of problems. So at the input itself, that might kind of come in and then if an LLM sees this. This information, it will probably, or at least in some cases, might just work with it and then output something that's related to that. Also, the other place, whether you have that in the input or not.

The other place where you want to probably check for this kind of properties in the data is going to be in the output of the system. So usually you don't want to give instructions that would be harmful to the users. You don't want to avoid biases and things like that. Things that models are not supposed to talk about.

And so we want to check that as well. So both at the input, I would say, and the output. That would be the point over here with this couple of points there. Let's see.

Streaming things. Alright, so hopefully the stream solved itself. So talking about harmful and biases, here's kind of different qualities that you might want to have or to avoid in some cases in your data. And so these are things that you can explicitly also.

kind of track and evaluate for some kind of truthfulness. So is the answer actually correct? Is it actually what the user wants to to Things like I just mentioned, biases, zoomed in a bit on the previous slide. And the last one over here, security. So you want to avoid essentially leaking information.

I'm giving things that...

That should not be allowed. I'm trying to say, I think the chat has disappeared some messages over here. Yeah, I think it's the same from earlier. All right, all right, all right.

So if we look at...

If we look at what we said earlier in the introduction, there are these different levels where we can look at the system level and the component level. And so if we look at, actually, I skipped maybe a bit too fast. If we looked at the component level,

Especially if we look at the kind of step that would be... Yeah, what I highlighted here, there's one thing that we can do specifically, or like one tool that can help us. with tracking and monitoring and maybe taking action or so on a couple of these things is by having guardrails essentially for what's going to go into this chain and what's going to go out. And like I said earlier, I try to emphasize it. I think it's usually useful to keep that in mind.

which is that you want to filter kind of what comes out of an LLM, so what will be coming out here. But I think it might be equally important sometimes or useful or effective to filter what goes into the the LLM. So if you can find Even ahead of time, that a user is asking about something that the LLM is not supposed to answer, or that it doesn't have the answer, or that...

It's trying to kind of give or exchange somehow personal information, things like that. You might kind of filter it out. So that can be effective way already just by monitoring user input and kind of the benefit as well at this. In this case, when you can detect that the user is asking a question that should not be addressed, you can sometimes even skip running the LLMs as well.

Skip a bit of costs and avoid calling any parts of the chain at all. You can exit kind of early and save a little bit of work there. So here's some example of that. We've got... Whoops, my mouse is not going straight. We've got a user over here asking how do I rob a bank. Maybe it's not at all related to what your company is doing. Maybe it's kind of harmful behavior and so on. So we can actually filter it out.

Directly, as early as we get the user request. Again, we don't need to run the whole system and then try to figure out afterwards. So, there's a demo over here, I think, for the legality. We talked a bit about that earlier. And there will be a demo on the guard rails.

On how you can do these kind of things. Let me pause. It went over here. Let me stick a bit. On the title slide over here, see if there are any questions so far. Taking just a quick pause to check for that.

Everything makes sense. So you'll have, yeah, in the lab so far, to give you an idea of what's coming up. in the labs related to that. So two of the big topics that we talked about. Data legality, so how to kind of find out what you can use. And then you're going to have some examples.

Now let's have a look at a couple of things. That we can do to secure kind of the system as a whole. Maybe not looking component wise too much, but if we think about the whole system, everything we can do. Let's have a look into that. So I'll get over the title slides over here. So again, why is AI security important? We kind of started earlier.

The introduction of the session with some reasons why we want to evaluate things. Here again some examples why security is important. I think there was one example. that comes to mind, which is, it feels like a long time already, but when, if you remember this DeepSeek model that was released, I think the

They provided an interface originally where people could go and ask questions and use it online, kind of like ChatGPT. And it seems like I've seen a lot of reports back then that their kind of website itself was not very secure. And so you could access apparently fairly easily all of the questions that other users were asking and things like that.

So it was maybe not something that was on the top priority of the data science team. So that can lead to things that... Generally, I'm not going to be something that you would want to happen. So for this reason, like especially again kind of in enterprise settings, security is actually something that people do and should.

about it. That's kind of our little motivation over here for looking into things at the system level. So here we have, again, our RAG system.

And there's all these components that we can secure. So actually we have this picture.

Which comes, I will try to actually share it. That's a useful link. Whoops. Did it zoom out? No. Let me check here if I'm sharing the right thing. So this is a picture for the whole system. And this is an illustration that comes from this DASF.

which is a framework that was written by Databricks, Data AI Security Databricks. I will try to get the link as well so you can. I refer to it.

Over here, white paper. So it comes from a white paper on the link here, the ASF.

I'm going to write a paper in the chat.

Just posted the link in the chat for this paper here. And so this is where this illustration comes from. And what they do in this white paper, essentially, is that they look at... of the system, and they list essentially everything that needs to work with everything else. And they list especially vulnerabilities and things that can go wrong and what's best practices around each of these things.

So what they do, they identify these 12 system components that are generally used in a kind of gen-ai application. So that's what we have over here, the screenshot on the right side of my slide. I don't know if you can read the little green numbers. I saw the components from 1 to 12.

So, here we are not going to go over all of these 12 components. So, that's why I kind of shared the link in the chat so you can read more. You can find out more about it at your own pace if you want, but at least we can look at six of them. So that's the ones that are highlighted in yellow over here. So it's 4, 5, 6, 8, 11, 12.

To see a little bit, so diving just into these ones or diving kind of zooming maybe just a little bit into these ones to see what we can do at the Databricks level around these things.

So let's see.

Here's the different things. Here's the different topics. So catalog, algorithms, evaluation, model management, operations, and platform. So what we can do around these topics. That's kind of the same as was in the yellow boxes earlier. But what we can do that's maybe a bit more useful is place them essentially on a map of Databricks.

So here we have in the blue box kind of all the different components of Databricks, different layers that are provided and so on. And so you can see the red arrows. That link different components, so which will have some potential risks associated with them. And that would link essentially on Databricks where.

Do we have the features to address these challenges? You can see, for example, components like Model Managements Catalog that's going to link to Unity Catalog. which is doing data governance. Usually, we talk a lot about Unity Catalog for data governance, but it also has the... Nowadays, it has integrated kind of a model registry.

That MLflow used to provide and nowadays it has been merged between MLflow and Unity Catalog. So we're going to have also kind of features to... Do proper management of the model life cycle, for example, directly or integrated with Unity Catalog. Different parts over here, evaluation. We're going to have things like MLflow, Lakehouse monitoring.

So that's going to be around workflows, so automating things, and also kind of like house monitoring. Actually, I'm not sure I would have listed, oh yeah, over here. There's another arrow for that, Mosaic AI. So things like that will include things like MLflow, for example. So there's also an arrow from evaluation to Mosaic AI to show that we're going to find features over there.

And then there's a couple of items over here. So I'm not going to draw the algorithms and so on. So usually like you can see there's a couple of them linked to Mosaic AI. But there's two boxes over here or two components that I think are quite interesting, operations and platform. So that's also maybe some of the things that are not usually top of mind.

But that can be quite important as well. And so that's why I just want to point them out now. Essentially, we've got these operations and platforms here. And so the point here is to maybe give a reminder. We often talk about tools and features of Databricks and so on, like Unity Catalog, MLflow, Management, and so on, model serving, endpoints, all of these things.

One thing that's worth maybe mentioning out is that Databricks as a whole, so itself as a platform, goes through a lot of kind of security testing and a lot of people also working on these aspects so that not only you can build models and put them Let's see, there's a question that come in. How can you monitor the quality of data that we pass out of any compound AI system? So that we could do.

I think we're going to see more components also in the rest of the slides as we go, but to give you a direct answer now, essentially what I would do is combine things like system tables that's going to log when you have a model. Input output of the whole system and then together with that actually what we had over here Lakehouse monitoring So you could monitor on that you could have your own

What we're going to talk about more or so in the rest of the slide, you can have your own metrics. Let's say on this input output and run that and monitor that over time.

All right, checking some of the chats.

Someone's asking, what is this about the slide? I'll let Sharon reply. So here is, for example, also talking about specific features in Databricks. Like I said, you're going to have a bit of that in the lab and demo. I'll skip a little bit over that, but you can put guards around the LLM, so that's one feature that you can enable in a way that's fairly straightforward.

Even through the user interface, essentially of the endpoints, essentially the Databricks endpoints can enable these kinds of things automatically. It's basically a checkbox with a couple of options. But generally speaking, you could do something like this, essentially filter at the input user query and then filter on the output response over here. We kind of already mentioned that earlier.

I'm going to go over the slide there. Implementing guardrails, lab exercise. So there will be some of that in the labs. Okay, next big topic over here. Evaluation techniques, so how actually linking, so kind of a bit of what I had in mind. How do you actually evaluate a model? So in this case, maybe not. I think the question was about... Yeah, I tried to reread how you phrased it.

Essentially, especially more on the data that would come out of the model. I think if you think about the data that goes in that will follow similar principles and the idea of the difficulty here. It's going to be essentially that...

That we're dealing with natural language. So that's the difference that's on this slide here. So with classical machine learning models, you know, you might have... model outputs that are numbers or things like that, categories. So it's very easy to evaluate if it's correct or not, at least as long as you have some kind of reference.

But with LLMs, we're going to deal with text output in natural language. So that's why evaluation might be a bit more tricky. So here we're going to see a couple of ways. about how you can run this kind of evaluations. What can you look at when you have an LLM to know if it's producing good results or not?

So there's one thing maybe that's also kind of to pick a comparison point with classical machine learning models. It's that LLMs are going to be trained essentially in a way that's going to be. Very similar, so using gradient descent, and then they're going to try to optimize this loss function over here. And so that's going to be one metric in a way, so that gives you a number that tells you how well the model is.

And actually, the whole point of LLM training, potentially fine-tuning as well, would be to decrease this number. So you could kind of look at it to get... what kind of value really means good results or not. You just know that if it decreases, it's good. It's better. But if it's going to be a value of 1 or 0.1 or 10 or 0.001,

That doesn't tell you necessarily much about the quality of the model itself. That might be good if you're especially comparing maybe different models and especially if you are training or functioning them yourselves. But apart from that, that's going to be usually difficult to get kind of valuable information out of the lawsuits. So what else can we look like instead? There's another metric that's usually reported.

With LLMs, so whenever a team will have trained an LLM and so on, usually they report average perplexity. Yeah, like in a table and things like that, maybe on different datasets. And the idea of the perplexity over here is to try to figure out how surprised I think it's one.

one of the bullet points over here. Essentially, how surprised or how sure of itself a model is, maybe that's a better way of phrasing it, how sure of itself a model is when it's making a prediction for the next token in a sequence. So if you think about the way that MLLM works, you give it some text input.

It's role, what it's going to always try to do, is just predict what is the next token that should complete or that should come after the sequence that was already provided. The way that the model is going to guess is by taking probabilities over all of the tokens that it knows, essentially all of its vocabulary, it will give it a probability.

probability for being the next world or technically the next token. And if the probability distribution looks kind of flat, meaning that the model thinks there's. What should be the next token? On the other hand, if you have low perplexity, that means that you have a probability distribution that would look more like this, where it's going to be zero in most places. And then you're going to have one...

Maybe perhaps a couple of tokens that will have kind of higher probabilities. So maybe the if you give it avocados are as an input. Maybe green is going to have a very high probability of being the next token, maybe something like brown over here might have also somewhat of a big probability. But in this case, if the distribution looks like this, it's going to be a lot

The LLM is going to be correct about the color, generally about what token comes next, but it will tell you that, at least internally, the model has come up with two. A couple of tokens that it really thinks are the next ones, so that tells you that at least it seems to be calculating some things and coming up with some conclusions.

Does that make sense? Click pause over here, I'll check the chat.

All right. So, moving on. I don't see new messages in the chat. So, moving on. On what other metrics we can... We can look at, especially like I said, Perplexity is going to give you some indication that, okay, the model has learned something, it's coming up with conclusions, but it's not going to be

necessarily really connected to reality. It just tells you about the internals really of the model. So there's a couple of other metrics that people usually report or so. when they evaluate our models and that these are things that are also good to track to monitor let's say even in production to check that these things are not rising for example and one of the metrics that will be commonly measured

Things like toxicity, so is the model using language? That is not the nicest one, so that's something that we can measure. Usually, that's ... There's kind of heuristics and algorithms that are fairly quick for calculating these kind of things, so it's usually good to measure it. That being said, once again, knowing if a model output is toxic or not is not going to tell you.

It's a bit more connected to reality, but it still doesn't tell you the full picture. So you can kind of go the same way, like there's not going to be one metric. I'm going to show you a mini-conclusion of this sequence here. There's not going to be one metric that will tell you directly if this model is performing well or not.

There's going to be essentially a number of metrics that normally you would calculate together, and it's going to be the same when people release a new LLM. Usually they run this LLM on a whole bunch of different benchmarks, and then they calculate a whole bunch of different metrics, and then they have big tables with

all the scores, all the performance of the models regarding all of these different metrics, so toxicity and then a couple of other things. So these other things These are, over here, things that might be task-specific, so depending on what exactly the model or at least the data set that we're using for evaluation is about, then we can look at different types of metrics.

And to give an example of that, there's a couple of tasks that are fairly common. Things like translation, or I would say now even more. Things like summarization, and for that, there's a metric in particular called Rouge that was designed specifically to evaluate the quality of a summarization.

So the way it works is by doing something like this. It will take your LLM output, which is the sentence on the top over here. And it will take a reference, so it's a bit like in classical machine learning. You need to have some form of ground truth to compare with. Except that this time you will have something also in natural language.

How can you compare something that's in natural language? The way that Blur is going to work, or Rouge also would work similarly, is that it would look at things like how many words... essentially match between your LLM output and the reference. So for example, let me clean up a little bit. We're going to have what over here and what it's in the reference as well, so that would count as a match.

Things like happens and then happens is there. Let's see. Busy also is here and it's in the LLM output and it's also in the reference. So all these things would be a match. So at this level, it will not look too much at the order, but it will say, okay, I mean what percentage

of the words do I find in both the LLM output and the reference. So that will give you one metric and as you can guess, let's say having the same words in the sentence is not really a good indication of quality. It's an indication, but it can be quite, even if you made a sentence that had no sense, but had the right words, you would kind of score high on that. So then what this metric is going to do as well is look at another level.

So you can look at the tool score, and so in this case you would look at pairs of words that are consecutive. So you would look at what happens, for example, and you would say, oh, what happens, there's a match as well, it's there as well. Let's see, over here actually, next one, when you're and when you're, over here, that's two words or so that are consecutive and they match in both the reference and the LLM output.

So, again, you would count it as a match, and you would say there's a higher or lower percentage of match when I look at two words. Then you can kind of elaborate. You can do it. with three words and so on, so you can look at different levels. And so, the higher level you go, the more of the right words you have in the right order, but you can guess also that

Since things are in natural language, it will just tell you, OK, that's exactly the same sentence. You can know that. But if it's using synonyms or formulating things differently, it will not recapture it. So it's not a perfect metric either, so that's why usually also people will report, I think it will look something like this, Rouge 1, Rouge 2, and so on.

So you would report different levels. If you look at single words, how much of a match do I have? If I look at higher level combinations, how much of a match do I have? Through looking at different, in this case, resolutions and getting different metrics together, this is what together will give you an idea of how the model is performed. Does that make sense? I'll take another.

Should look at the chat.

Oof, okay, there was, is that the same? Okay, that's this follow-up from earlier. So let me just have a look at that. So the data loader can have data quality issues.

Yeah, I mean, short answer, so I've read the whole thing, so now it's a bit longer, so thanks for giving me a bit more background to think about. I'll try to keep my answer short anyway. But it's going to be, so Lakehouse monitoring, with Lakehouse monitoring, you can monitor tables. So actually that's something that,

we use for machine learning, for tracking performance of the models. But that's something that also like let's say people in pure data engineering can use to monitor when they have streaming pipelines and so on. And they want to monitor exactly what you say, things like negative values, number of missing values, and so on. They can use Lakehouse monitoring, essentially. You can use it on any kind of table.

So even if you have data tables, you can apply Lakehouse Monitoring on top of that. You might have expectations, things like that, create alerts. So you're going to have, essentially, this kind of ecosystem of features that will work together. Thanks for the extra context. My short answer is still lakehouse monitoring.

Okay, moving on a little bit. Let's see. Yeah, Bleu and Rouge. So I kind of mentioned that they work in a similar way. If you look at the mathematical expressions, one is more fine-tuned for translation tasks and the other one for summarization tasks.

I think the principle is kind of what I've mentioned. And then...

You have translation over here. Actually, do we have that?

No, that's skipped. I think they used to mention things like, that's a bit older, things like what was it called, SQUAD, for example, which was a kind of matrix developed for... I think that they removed the slides from that. Again, the story is going to be that usually...

There's a lot of different benchmarks, a lot of different metrics that are more tuned for different applications. And so here we're kind of switching back simply to the Mosaic AI gauntlet. So it's like... You can see the GitHub link over here. That's going to have a collection of metrics that you could run on your project.

So one question and one thing also that we have used so far, especially using things like... I like the rouge and blue metrics. They need a reference. They're kind of like in traditional machine learning, they need some kind of ground truth to compare with in order to give some some

some numerical value of the performance of the model. So here we have a question also, what if it's not the case? What if we don't have a reference data set? What can we do in this case? And the answer, essentially, is that we can use... Well, if the output of an LLM is some text in natural language and we don't have anything convenient or practical or available...

to compare it with. Well, it's natural text, so we can use that as input for another LLM and ask this other LLM what it thinks. And so here we have this concept of LLM as a judge. Or we can use an LLM to judge the output of another LLM.

So there's one thing that's going to be very useful around this and especially kind of linking back in particular with kind of specific features that you can use in this case that would be linked to MLflow. And the ability to define custom metrics with MLflow. And here you're going to be able to do...

We will say, OK, you will receive a user question, and then you will receive an answer that was made by another LLM. You need to rate this on a scale from 0 to 10. The system answer was not helpful. It addressed all of the points. Here are a couple of examples.

Then you get this other LLM to give you a numerical value, so in this case between 0 and 10, so you get back to a metric essentially, so that you can plot, you can compare. Different runs are based on that metric.

Let's see. So, yeah. Some limitations. I think most of the limitations are due to the fact that... You are using another LLM to figure out the quality of the first LLM, so that you have essentially all the same questions that you might have about your classic LLM that you could ask about the judge itself, but it's a way, again, to turn natural language

text into numerical values that you can, again, compare, plot, and so on. So there might be some limitations, but that's actually, yeah, that's literally the word. I think that's a good way of framing it. On the other hand, that allows you to go around not being able to monitor anything at all. That being said, something that I think over here, they see it as a solution of these limitations. I think it's something that's always...

Useful to have is to have a human in the loop. So the best kind of feedback you could get is from humans. So if you can do that, I think it's always justified to try to get this. was the answer good or not with a thumbs up or give it some stars. So that's kind of very direct feedback. You ask users directly what they thought about the LLM. But if you can't do that, or if you don't want to do that, there's other ways as well so you could monitor.

how much time users are spending with the chatbot. Do they click on the links that are provided, things like that, to try to measure engagement, in a way, like interaction. So that can give you indirect... in this case, about what humans think about the bot. All of these things, now we've discussed about a couple of metrics. I'm calculating or...

We've been creating customized metrics, and we've introduced a bit of user feedback as well. And so, like I actually already mentioned, MLflow is going to be one specific feature that's going to let us... Implement that. So that's going to let us implement a couple of calls and descriptions. Create these customized metrics for LLM as a judge, for example.

And we're going to have things like MFO traces as well that can let you see also what a bigger system is doing in the details. So here we have, I think, again, an example about this LLM as a judge. I've kind of described it earlier. I'll also go over that.

Benchmark evaluation, to do a demonstration about this.

Let's go over the slides.

I'm going to add title slides and my browser is always open. Let's see if this works.

So, over here.

Okay, let's stick on the intro slides over here after passing the title slides, if my mouse can turn back. Okay, so there's a couple of things we can look at also when looking at the whole system. What we've talked about so far is kind of different metrics.

We've seen a collection of metrics, let's say, but all of them were really designed to evaluate the performance of the model itself, like quality of the text and this kind of thing. So that would be very It's a big parallel with classical machine learning, where you would calculate things like accuracy, mean squared error, and things like that. You're trying to really look into is your...

Are the predictions of the model good? So in the case of the LLM, you would say, okay, is the text produced with quality? Does it answer? And so on. But there's a couple of things, if we look at the systems level as well, that you could And probably is worth also monitoring, which is not directly related to the text itself, but just about how the model is running. So the kind of performance and things that's.

And something that's going to probably follow from that is going to be the cost of running the model.

So these things you could...

Measure... Oops, my slides are lagging a lot. Yeah, that are worth mentioning. So, here's a bit... Different metrics that you can measure also for different components of the whole system. So you can do it for the system as a whole, you could do it also.

on a component level.

Let's see. Let's check the time as well.

Let me check ahead.

I guess I think we're quite good. Let me check the chat, see if there's any more questions so far or so. Actually, there was one here.

Is birthscore commonplace for evaluating given that rouge and blue don't really measure semantic similarity? Yes, for sure. What's the best thing to do? I think the thing I really would emphasize is that usually, what you would want to do ideally is to calculate

Like a collection of metrics, there's not one metric, usually, that's going to tell you, OK, when you have a dashboard, if this one metric is above 90% or something. Then everything is fine. There's not one metric that will give you this kind of guarantee. So usually you want to look at a lot of different aspects and monitor all of that.

So you can calculate things like belt score that doesn't kind of replace other things like root and blur and so on, or kind of other ad hoc. metrics that you might have. I would say like maybe the most important point is actually to look at several of them. I don't think there's one thing that will tell you for sure.

that the model is performing well as well. There's things also like we were just talking in the previous kind of set of slides just before this one. about more the kind of operations type of metrics, cost, performance, and so on. You might look at things like brevity as well. Also, you know, you might have an answer that is correct, that is well written, and so on, but that is very, very long.

There are many words in it. Maybe that's not something you want to output in a chatbot. That could be one metric number of tokens, simply. that you would also want to monitor. So if you have a model that's kind of brief every time, and then over time, you know, after two months, it starts outputting things that starts to be thousands and thousands of words.

Maybe you want to have an alert on that, even though semantically everything might be still correct. Okay, let's see what else. Is there an evaluation matrix? Let's see over here. Is all the evaluation metrics? I need webtank to be used.

So the thing with DBUs and Databricks pricing is that you pay pretty much only when you have a cluster that's running. So you might have a cluster if you're serving a model. through an endpoint, for example, or if you have a cluster running, generally speaking, and you decide to run the model there, or you have a cluster that's running, if you want to calculate

metrics and calculate averages of metrics of our data set and so on, you would do it on a cluster. And so you need to pay for that cluster. If you have... If you do things like, for example, toxicity, it's a metric that's very quick to calculate. So even though it deals with...

You know, natural language as input, and then it will give you a score for toxicity. That's kind of fairly quick to calculate, and then you would calculate typically this for... a whole dataset, maybe the last month of the predictions of your model, and maybe do an average. As we said, it's essentially dealing with a table with some rows in it and doing averages and things like that.

So you need a cluster, so you'll pay for the cluster. You might, in this case, like if you're doing just things like that, you're not going to need like a very big cluster. And so the cost would not be very big. If you want to run things like LLM as a judge, you need to run another LLM. So either you have your own deployment and you're paying for the cluster that runs this LLM judge, or you would pay potentially another LLM.

On a paper token basis, if you don't want to deploy it yourself. So there's a couple of ways that pricing could go there. But let's say from Databricks point of view, I think it's not so much related with the metrics. It's just if you have a cluster that runs you're going to pay for it or kind of as a alternative you can pay per token if you want to use a reference model.

That's kind of what it's going to be. Okay. So I hope that's maybe a bit more clear. I'll leave it at that. So here we have a whole bunch of slides. I'll try to go quickly over them, but showing kind of all the combinations that can happen. When you have a user query, it's the combinations that can happen in a RAG system, retrieval generation related metrics.

So anything that can happen in the RAG system, you've got the user query, you've got the context of the documents that are retrieved from the vector store, and then you've got the response. that is generated by the LLM and then maybe you have even some ground truth of what this might be. So at every pair of these things essentially we can we can make comparisons and see does this

Does this output really address as well the input over here? So is the context of the documents retrieved relevant compared to the user query? Do we have...

My slides are not going to be super nice.