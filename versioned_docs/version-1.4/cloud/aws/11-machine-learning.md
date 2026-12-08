# Machine Learning and AI

AWS offers ML and AI at three levels:

- **Generative AI** on hosted foundation models (Bedrock)
- **Build-your-own ML** platform (SageMaker AI)
- **Ready-made AI services** that do one job behind an API (OCR, speech, translation, and so on)

Pick the highest level that solves the problem. Calling Textract is far less work than training an OCR model.

## Generative AI

### Amazon Bedrock

A managed API to foundation models from several providers: Anthropic Claude, Amazon Nova, Meta Llama, Mistral and others. There are no servers or GPUs to manage. Your prompts and outputs aren't used to train the providers' models.

- **Pricing**: on-demand (per input and output token), batch inference (cheaper, asynchronous), or provisioned throughput (reserved capacity, needed to serve custom models).
- **Knowledge Bases**: managed RAG. Point it at S3 or other sources, and it chunks, embeds and stores the vectors (OpenSearch Serverless, Aurora PostgreSQL, S3 Vectors and others), then retrieves context at query time.
- **Agents**: models that call your APIs or Lambda functions to complete multi-step tasks.
- **AgentCore**: infrastructure for running and operating your own agents (runtime, memory, identity, tool gateway, observability), whatever framework they're built with.
- **Guardrails**: filters for harmful content, denied topics, PII redaction and grounding checks, applied to inputs and outputs.
- **Customization**: fine-tuning and continued pre-training on some models, plus model evaluation to compare models on your own data.

See the [Agentic AI](../../agentic-ai/00-introduction.md) section for RAG and agent concepts that aren't AWS-specific.

### Amazon Q

- **Q Business**: an assistant over company data (documents, wikis, SaaS apps) that respects each user's access rights.
- **Q Developer**: a coding assistant in the IDE and the console. It also answers questions about your AWS resources.

## SageMaker AI

The platform for training and hosting your own models. In December 2024 AWS renamed the original service **Amazon SageMaker AI**. The name **Amazon SageMaker** now covers a wider product: a unified studio that brings data (lakehouse, SQL, Glue/EMR) and ML/AI work together in one place.

| Stage | Component |
|-------|-----------|
| Label data | **Ground Truth**: human or assisted labeling |
| Explore and build | **Studio** (notebooks, IDE), **Canvas** (no-code), **JumpStart** (pre-trained models and solutions) |
| Features | **Feature Store**: online (low latency) and offline (S3) feature storage |
| Train | **Training jobs** on managed instances. Spot training cuts cost. Automatic model tuning searches hyperparameters |
| Track and ship | **Model Registry** (versions, approval), **Pipelines** (ML CI/CD) |
| Monitor | **Model Monitor** (data and model drift), **Clarify** (bias, explainability) |

### Inference options

| Option | When |
|--------|------|
| **Real-time endpoint** | Steady traffic, low latency, always-on instances |
| **Serverless inference** | Spiky or low traffic. Scales to zero, tolerates cold starts |
| **Asynchronous inference** | Large payloads or long processing (minutes). Requests are queued |
| **Batch transform** | Score a whole dataset in S3 offline. No endpoint kept running |

Deploying a model on an endpoint takes three steps: create a **model** (artifact + container), an **endpoint configuration** (instance type and count), then the **endpoint**.

## AI services

| Service | What it does |
|---------|--------------|
| **Comprehend** | NLP on text: sentiment, entities, key phrases, language, PII detection, custom classifiers |
| **Comprehend Medical** | Extracts medical entities and protected health information (PHI) from clinical text |
| **Textract** | Extracts text, handwriting, forms and tables from scanned documents. More than plain OCR |
| **Rekognition** | Image and video analysis: objects, faces, text, unsafe content |
| **Transcribe** | Speech to text, with speaker labels and subtitles. Real-time or batch |
| **Polly** | Text to speech in many languages and voices |
| **Translate** | Machine translation between languages |
| **Lex** | Chatbots and voice bots (the engine behind Alexa-style intents) |
| **Kendra** | Enterprise search over documents using natural-language questions |
| **Personalize** | Real-time recommendations from your user-interaction data |

:::note
**Amazon Forecast** is closed to new customers. AWS points to SageMaker Canvas for time-series forecasting. **Amazon Fraud Detector** has been in maintenance (closed to new customers) since November 7, 2025.
:::

## Example: chaining AI services

A mobile app uploads an image of text. A Step Functions workflow then extracts the text (Textract), detects its language (Comprehend), translates it (Translate), and reads it aloud (Polly). The audio is stored in S3.

![Mobile app chaining AI services with Step Functions](./images/mobile-ml.png)
