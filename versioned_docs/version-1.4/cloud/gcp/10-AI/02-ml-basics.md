# Machine learning basics

The core vocabulary behind the ML services on this site. Enough to choose a problem type, spot overfitting and read an evaluation report. For more background see [Machine learning background](../../../agentic-ai/10-machine-learning-background.md).

![Supervised learning (classification, regression) and unsupervised learning (clustering, association, dimensionality reduction), with an example for each](./img/model_types.png)

## Supervised learning

Train on historical examples that have the answer (the **label**), so the model learns to predict the label from the inputs (the **features**). Example: predict a person's income (label) from age, job and city (features).

- **Classification:** the label is a category from a fixed set. Binary (spam or not) or multi-class (which product category).
- **Regression:** the label is a continuous number (price, demand, temperature).

## Unsupervised learning

No labels: the model finds structure in the data.

- **Clustering:** group similar items, for example customer segments.
- **Association:** find items that occur together, for example products bought together.
- **Anomaly detection:** spot unusual records, for example fraud or failing sensors.
- **Dimensionality reduction:** compress many features into fewer while keeping most of the information.
- **Topic modeling:** discover themes in a collection of documents.

## Recommendation

Suggest items based on behavior: what a user rated, bought or watched, and what similar users liked. Often combines collaborative filtering with features about items and users.

## Splitting the data

- **Training set:** the model learns from it.
- **Validation set:** used to tune hyperparameters and choose between models.
- **Test set:** held back until the end to estimate real-world performance. Use it once.
- For time series, split by time (train on the past, test on the future), never randomly.

## Overfitting

The model memorizes the training data, noise included, and performs badly on new data. The sign: high training accuracy, much lower validation accuracy.

- **Causes:** too little training data, too many features or too complex a model, noisy labels.
- **Fixes:**
  - More (and cleaner) data.
  - A simpler model or fewer features.
  - Regularization (below).
  - Early stopping and cross-validation.

**Underfitting** is the opposite: the model is too simple to capture the pattern, and both training and validation scores are poor.

## Regularization

Techniques that penalize complexity so the model generalizes better.

- **L1 (lasso):** adds the absolute value of the weights to the loss. Pushes some weights to exactly zero, which also selects features.
- **L2 (ridge):** adds the squared weights to the loss. Keeps all weights small.
- **Dropout** (neural networks): randomly ignores some neurons during training, so the network can't rely on any single one.
- **Early stopping:** stop training when the validation score stops improving.
- Increasing the regularization strength reduces overfitting; too much causes underfitting.

## Wide and deep models

- **Wide models** (linear models on many sparse, crossed features) are good at **memorization**: learning specific, frequent combinations.
- **Deep models** (neural networks with embeddings) are good at **generalization**: handling combinations never seen in training.
- **Wide and deep** combines both in one model, which works well for recommendation and ranking.

## Evaluation metrics

- **Classification:**
  - **Precision:** of the items predicted positive, how many are positive. Matters when false alarms are costly.
  - **Recall:** of the actual positives, how many the model found. Matters when misses are costly.
  - **F1:** harmonic mean of precision and recall.
  - **ROC AUC:** how well the model ranks positives above negatives, across all thresholds.
  - Accuracy is misleading on imbalanced data (99% accuracy by always predicting "not fraud").
- **Regression:** **RMSE** (penalizes large errors), **MAE** (average absolute error, easier to explain), **R²** (share of variance explained).
