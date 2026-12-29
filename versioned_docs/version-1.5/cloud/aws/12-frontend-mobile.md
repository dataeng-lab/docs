# Front-end and Mobile

These services handle what sits around a web or mobile app: hosting the front end, wiring up a backend, testing on real devices, and messaging users.

## AWS Amplify

A toolkit for front-end developers to ship full-stack apps without assembling every AWS piece by hand.

- **Hosting**: Git-based CI/CD and hosting for static sites, SPAs and SSR frameworks (Next.js, Nuxt and others). Each branch gets its own deployment (e.g. `dev`, `main`), and pull requests can get preview URLs. Custom domains with managed HTTPS.
- **Backend (Gen 2)**: you define the backend in TypeScript, and Amplify provisions it with the CDK. Typical pieces are auth (Cognito), data (AppSync + DynamoDB), storage (S3) and functions (Lambda). Each developer can get a personal cloud sandbox.
- **Libraries and UI components**: client libraries for web, React Native, Flutter, Swift and Android to call those backends.

Amplify Gen 1 used a CLI and a visual Studio. New projects should use Gen 2.

## AWS Device Farm

Runs your app on real phones and tablets hosted by AWS.

- **Automated testing**: upload the app and a test suite (Appium, Espresso, XCUITest) or use the built-in fuzz test. Runs in parallel across many devices and returns logs, videos and screenshots.
- **Remote access**: tap and swipe on a real device from your browser to reproduce a bug.
- Also runs Selenium tests against desktop browsers.

## Messaging users

### Amazon SES

Simple Email Service sends and receives email at scale: transactional mail (receipts, password resets) and bulk mail. Supports SMTP or the API. Handles DKIM/SPF setup, bounce and complaint tracking, and dedicated IPs. New accounts start in a sandbox (verified recipients only) until you request production access.

### AWS End User Messaging

The API for SMS, voice, push notifications and WhatsApp messages (formerly part of Pinpoint). Use it to send OTP codes, alerts and notifications from your app.

:::note
**Amazon Pinpoint** reached end of support on **October 30, 2026**. Its console and resources are no longer accessible. SMS, voice, push and OTP features live on in AWS End User Messaging. Campaigns and journeys (segmented marketing messages) move to Amazon Connect.
:::
