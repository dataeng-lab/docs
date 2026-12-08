---
title: Machine Learning Background
---

# Machine Learning Background

LLMs and agents get the attention, but most production AI is still classic machine learning: churn scores,
fraud detection, demand forecasts, recommendations. Agents often call these models as tools. The concepts below
are the ones where data engineering decisions directly decide whether a model works.

## Training and inference

- **Training** is when a model learns patterns from historical data.
- **Inference** is when the trained model produces predictions on new data. It can run in **batch** (score all
  customers every night and write a table), **online** (score a payment while the customer waits, in
  milliseconds), or on a **stream** (score events as they arrive from Kafka).

Data engineers usually own the data feeding both, and the tables where predictions land.

## Features and labels

A **feature** is an input to the model: number of orders in the last 30 days, average basket value, days since
last login. A **label** is the answer the model learns to predict: did the customer churn, was the transaction
fraudulent.

Most features are aggregations over time windows, which makes them ordinary SQL or Spark jobs, with one
difference that matters a lot: time.

## Point-in-time correctness and leakage

To train a model that predicts churn next month, each training example must use only the data that existed
at the moment the prediction would have been made. If a feature is computed with data from after that moment,
the model learns from the future.

That's **data leakage**. A model with leakage looks excellent in testing and fails in production, because the
future information isn't there anymore. Typical sources:

- A feature computed over the full history instead of the history up to each example's date.
- A column that's only filled in after the outcome is known (`collection_status` in a loan default model,
  `refund_reason` in a fraud model).
- Joining a dimension table in its current state instead of the state at the time (a customer's current
  segment rather than the segment they had then).

Preventing it is a data modeling job: keep history (slowly changing dimensions, event logs, table snapshots or
[Iceberg time travel](../data/06-apache-iceberg/05-time-travel-and-branching.md)), and join features **as of**
each example's timestamp.

![Timeline for one training example with a prediction time of 1 June. orders_last_90d, computed from 1 March to 31 May, is correct. total_orders computed over the full history, and refund_reason filled in during July, use data from after the prediction time: that is leakage. The label, whether the customer churned in June, lies after the prediction time](./img/point-in-time.excalidraw.svg)

## Training-serving skew

**Training-serving skew** happens when a feature is computed one way for training (a Spark job over the
lakehouse) and another way at inference (a Python service reading a database). Small differences, such as a
time zone, how nulls are handled, or whether a window includes today, shift the inputs and degrade predictions
without any error.

The fix is to define each feature once and use the same definition for both paths. That's the main reason
feature stores exist.

## Feature stores

A **feature store** (Feast, Tecton, or the ones built into cloud ML platforms) manages feature definitions and
serves them two ways:

- An **offline store** (usually the lakehouse) with full history, for building point-in-time-correct training
  sets.
- An **online store** (a low-latency key-value database) with the latest values, for real-time inference.

Pipelines compute features once and write to both. Whether you need a dedicated product depends on scale. For
batch-only use cases, well-modelled tables with history are often enough.

## Drift

The world changes after the model is trained.

- **Data drift**: the input distribution shifts. A new marketing channel brings different customers, a source
  system changes a default value, a pipeline bug fills a column with nulls.
- **Concept drift**: the relationship between inputs and outcome changes. Fraudsters adapt; what predicted
  churn last year doesn't anymore.

Monitoring for drift looks a lot like data quality monitoring: track feature distributions, null rates and
volumes over time, and compare them with the training data. Also store every prediction, and join it with the
actual outcome when it becomes known, so model performance can be measured in production.

## Reproducibility

Months later, someone will ask which data a model was trained on. Being able to answer requires:

- **Versioned training datasets**: a snapshot, a table version or an Iceberg snapshot ID, not "the table as it
  is today".
- **Versioned feature code**, in Git like any pipeline.
- A **model registry** (MLflow, for example) that links each model version to its dataset version, code
  commit, parameters and evaluation metrics.

## Evaluation metrics in brief

You don't usually pick the metrics, but you should be able to read them:

- **Classification**: precision (of the cases flagged, how many were right), recall (of the real cases, how
  many were found), F1 (a balance of both). **Accuracy** misleads on imbalanced data: if 0.1 percent of
  transactions are fraud, a model that never flags anything is 99.9 percent accurate and useless.
- **Regression**: MAE (average error in the target's unit), RMSE (penalises large errors more).
- **Ranking and recommendation**: precision@k, recall@k, NDCG (whether the best items come first).

Time-based data needs time-based splits: train on older data, test on newer data. A random split lets the model
see the future and inflates every metric above.
