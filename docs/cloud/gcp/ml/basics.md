# Basics

1. [Basics](#basics)
2. [Overfitting](#overfitting)

## Basics <a name="basics"></a>

- **Supervised Learning**

Based on historical data that has labels, train a model to predict the values of labels (dependent variable) based on features.
Example: predict a person's income (label) based on age (feature)

- Two groups of supervised learning
  - **Classification:** train an algorithm to predict a dependent variable that is **categorical** (belonging to a discrete, finite set of values)
    - Binary classification
    - Multiple classification
  - **Regression:** predict a continuous variable

- **Recommendation engines:**
  - Suggest based on behavior
  - Ex: based on ratings, suggest products to the customer
- **Unsupervised Learning:** tries to find patterns or discover the underlying structure in a given data set
  - Clustering
  - Anomaly detection
  - Topic modeling

## Overfitting <a name="overfitting"></a>

- Model is unable to generalize to new data
- Causes
  - Not enough training data
  - Too many features (too complex model)
  - Model fitted too necessary features **Noise**

- Solutions
  - More data
  - Make the model less complex
  - Remove noise from the model by **increasing the regularization** parameters

- What's regularization?

- Wide neural and deep neural?
  - Wide models are used for memorization. Deep models are for generalization
  - Deep and wide models are ideal for a recommendation application.
