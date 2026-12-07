# ML in GCP

It offers four options to build ML models

- **BigQuery ML:** uses SQL queries to create ML models
- **Pre-built APIs:** programming options
- **AutoML:** no-code option to build models on Vertex AI
- **Custom training:** custom environment

![ML options in GCP](../screenshots/ml/gcp_ml_options.png)

Source: Google training session

## How to choose?

![How to choose an ML option](../screenshots/ml/choose_model.png)

## Pre-built APIs

- Natural Language API
  - Extract entities
  - Detect sentiments
  - Analyze syntax
  - Classify content
- Vision API
  - Label & web detection
  - Logo detection
  - Landmark detection
  - Crop hints
  - Explicit content detection

- Cloud Speech-to-Text API
  - Three types of recognition
    - Sync (REST and gRPC): 1 minute or less
    - Async (REST and gRPC): up to 480 minutes
    - Streaming (gRPC): for real-time speech
  - Sample rate between 8000 Hz and 48000 Hz
  - Recommended 16000 Hz
  - No need to resample existing audio

## AutoML

- Transfer learning
- Neural Architecture Search: find the optimal model for the relevant project.

## Custom training

- Vertex AI Workbench
  - Pre-built container: TensorFlow, PyTorch, Scikit-learn, ...
  - Custom container

## Vertex AI

1. Data preparation
   - Upload data: text, tabular, image, video
   - Feature engineering

2. Train model
   - Model training
   - Model evaluation

   ![Model types](../screenshots/ml/model_types.png)

   Source: Google training session

3. Model serving
   - Model deployment
   - Model monitoring

## BigQuery ML

- Extract data from dataset
- Create the model (specify the type, hyperparameters)
- Evaluate model
- Predict
