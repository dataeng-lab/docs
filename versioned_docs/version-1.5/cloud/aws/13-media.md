# Media Services

Video work on AWS splits into file-based processing (convert a file you already have) and live streaming (encode and deliver as it happens). The AWS Elemental services cover broadcast-grade video. Kinesis Video Streams and IVS cover devices and interactive streams.

## AWS Elemental MediaConvert

File-based transcoding. You submit a job that reads a video from S3 and writes the renditions you need (resolutions, bitrates, HLS/DASH packages, captions, thumbnails) back to S3. Billed per minute of output.

:::note
**Amazon Elastic Transcoder** was discontinued on **November 13, 2025**. Use MediaConvert instead.
:::

## Live video

- **Elemental MediaLive**: live encoding. It takes a live feed and encodes it into adaptive bitrate outputs.
- **Elemental MediaPackage**: packages live or on-demand video into HLS, DASH and other formats, with DRM and time-shift, for delivery through CloudFront.
- **Amazon IVS (Interactive Video Service)**: managed low-latency live streaming with player SDKs, including chat and real-time multi-host streams. The quick option when you just want "Twitch-style streaming in my app".

## Amazon Kinesis Video Streams

Ingests and stores video (and other time-encoded data such as audio or radar) from many devices: cameras, phones, drones.

- Producer SDKs stream from devices. Video is stored durably for a retention period you choose.
- Playback through HLS or DASH, or pull fragments with the API for your own processing.
- **WebRTC** support for real-time, two-way, low-latency media (e.g. camera to browser).
- Common pattern: run Rekognition Video or a SageMaker model on the stream to detect people, faces or events.
