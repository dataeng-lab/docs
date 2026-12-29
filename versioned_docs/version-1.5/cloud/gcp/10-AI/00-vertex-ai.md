# Vertex AI

Vertex AI is Google Cloud's platform for machine learning and generative AI: calling foundation models such as Gemini, building agents, and training, deploying and monitoring your own models. Use it when you need more than a pre-built API: your own data, your own models, or LLM applications that run inside your Google Cloud project.

:::note
Vertex AI replaced AI Platform. Legacy AI Platform Training and Prediction shut down on April 7, 2025, and AI Platform Pipelines on January 31, 2025. Datalab is gone too; use Vertex AI Workbench or Colab Enterprise. In 2026 Google also started presenting Vertex AI as part of the **Gemini Enterprise Agent Platform**. APIs, SDKs and IAM roles still use the Vertex AI names.
:::

## Choosing an approach

Google Cloud offers four ways to get a model, from no code to full control:

| | BigQuery ML | Pre-built APIs | AutoML | Custom training |
|---|---|---|---|---|
| Data type | Tabular | Tabular, image, text, video | Tabular, image, text, video | Any |
| Training data needed | Medium to large | None | Small to medium | Medium to large |
| ML and coding skill | Medium (SQL) | Low | Low | High |
| Hyperparameter control | Some | None | None | Full |
| Choose it when | Data is in BigQuery and you know SQL | A generic task is enough (OCR, translation, sentiment) | You want a model on your own labeled data without writing training code | You need full control of the model and training loop |

For many text and image tasks, prompting a Gemini model now replaces both pre-built APIs and simple AutoML models. See [BigQuery](../06-Analytics/00-bigquery.md) for BigQuery ML and [Pre-built AI APIs](./01-prebuilt-ai-apis.md).

## Generative AI

- **Model Garden:** catalog of models you can call or deploy. Google's **Gemini** models (text, code, image, audio, video input), plus partner models such as Anthropic Claude and open models such as Llama, Mistral and Gemma.
- **Vertex AI Studio:** console UI to try prompts, compare models and save prompts.
- **Grounding:** connect model answers to Google Search or to your own data, so the model cites sources instead of guessing.
- **RAG Engine** and **Vertex AI Search:** index your documents and retrieve relevant passages for retrieval-augmented generation. Vector Search is the underlying vector database.
- **Agents:** Agent Builder and Agent Engine (Google renames these often) help build, deploy and run agents that call tools and APIs, including with the open-source Agent Development Kit.
- **Tuning:** supervised fine-tuning of some Gemini and open models on your examples.
- **Evaluation:** compare models and prompts against your test set with automatic metrics or a model-as-judge.
- Data sent to Gemini on Vertex AI isn't used to train Google's models, and you choose the region where it's processed.

See the [Agentic AI section](../../../agentic-ai/00-introduction.md) for how these pieces fit together in practice.

## Predictive ML

### AutoML

- Trains a model on your labeled data with no training code. Uses **transfer learning** (starting from pre-trained models) and **neural architecture search** (trying model structures automatically).
- Covers tabular classification and regression, forecasting, image and video tasks.

### Custom training

- Run your own training code (TensorFlow, PyTorch, scikit-learn, XGBoost, JAX) in a **prebuilt container** or your **custom container**.
- Choose machine types, GPUs or TPUs. **Distributed training** splits the work across a cluster: worker replicas process parts of the data, and for some setups parameter servers or a chief replica coordinate the shared model state.
- **Hyperparameter tuning** jobs run many trials and search for the best values.

### Notebooks

- **Vertex AI Workbench** instances: managed JupyterLab VMs.
- **Colab Enterprise:** managed Colab notebooks with your project's IAM and networking.

### MLOps

- **Vertex AI Pipelines:** runs Kubeflow Pipelines or TFX pipelines serverlessly, so training, evaluation and deployment are repeatable.
- **Feature Store:** serves features from BigQuery with low latency for online prediction, keeping training and serving consistent.
- **Model Registry:** versions models and tracks which version is deployed.
- **Experiments** and **Metadata:** track runs, parameters and metrics.

## Serving models

- **Online prediction:** deploy a model to an **endpoint** (managed VMs, with autoscaling) and call it over REST or gRPC for low-latency predictions.
- **Batch prediction:** run a model over files in Cloud Storage or a BigQuery table asynchronously. Cheaper, no endpoint to keep running.
- **Model Monitoring** watches deployed models for training-serving skew and drift in input features.

## Gotchas

- Endpoints bill for their nodes while deployed, even with no traffic. Undeploy models you don't use.
- Gemini quotas are per region and per model. Request increases before launching, or use provisioned throughput for guaranteed capacity.
- Model and feature names change often. Check the current docs when following an older tutorial.
