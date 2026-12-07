# AI Platform

- Components of a distributed model
  - **Master:** manages other nodes
  - **Workers:** work on a portion of the training
  - **Parameter servers:** coordinate shared model state between workers

- Types of predictions
  - **Online**
    - Real-time processing with fully managed ML Engine
    - No Docker container required & supports multiple frameworks
  - **Batch**
    - For asynchronous operations
    - Scales to terabytes of data
- Terminology
  - Model
  - Version: instance of a model
  - Job: interaction with AI Platform

## IAM Roles

- Project and Model roles
  - Admin
  - Developer
  - Viewer
- Model-only roles
  - Model Owner: full access to model and versions
  - Model User:
    - Read models and use for prediction
    - Easy to share specific models

## Machine scale

- BASIC
- STANDARD_1
- PREMIUM_1
- BASIC_GPU
- CUSTOM

- GPU (Graphics Processing Unit) / TPU (Tensor Processing Unit)
