# Pre-built AI APIs

Google's pre-trained models for common tasks, called through a simple API with no training data or ML skills needed. Use them when a generic model does the job: reading text from images, transcribing calls, translating, detecting sentiment.

:::tip
Gemini models on [Vertex AI](./00-vertex-ai.md) can now do many of these tasks from a prompt, often with better results on unusual inputs. The dedicated APIs are still simpler, cheaper and more predictable for high-volume, well-defined tasks.
:::

## Vision API

- Label detection (what's in the image) and web detection (similar images online).
- Text detection (OCR), including handwriting and dense documents.
- Logo, landmark and face detection (faces, not identities).
- Object localization, crop hints, dominant colors.
- SafeSearch: flags explicit or violent content.

## Natural Language API

- Entity extraction (people, places, organizations) with links to knowledge graph entries.
- Sentiment analysis for a document and per entity.
- Syntax analysis (tokens, parts of speech, dependencies).
- Content classification into a fixed taxonomy.

## Speech-to-Text

- Three recognition modes:
  - **Synchronous:** audio up to about 1 minute, result in the response.
  - **Asynchronous (batch):** longer audio from Cloud Storage, result retrieved later.
  - **Streaming:** real-time transcription over gRPC.
- Accepts sample rates from 8,000 to 48,000 Hz. Record at 16,000 Hz or higher if you can, but send existing audio at its native rate: resampling doesn't improve accuracy.
- Speaker diarization, automatic punctuation, word timestamps, and specialized models (phone calls, medical, video).

## Text-to-Speech

- Converts text or SSML to natural-sounding speech, with many voices and languages, including high-quality neural voices and custom voices.

## Translation

- **Cloud Translation API:** translates text and documents between many languages, with glossaries to keep terms consistent and custom models (AutoML translation) for domain vocabulary.

## Video Intelligence API

- Labels, shot changes, object tracking, text detection and explicit content detection in video files.

## Document AI

- Processors that extract structured data from documents: general OCR and form parsing, plus specialized processors for invoices, receipts, IDs and other document types.
- Custom extractors can be trained on your own document types, with generative AI under the hood.
- Common pipeline: Cloud Storage upload, then Document AI, then results to BigQuery.
