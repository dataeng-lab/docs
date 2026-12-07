# EventBridge

- Formerly CloudWatch Events
- **Schedule:** cron jobs
- **Event pattern:** rules that react to a service doing something
- Triggers Lambda functions, sends SQS/SNS messages, ...
- **Event bus types:** default, partner, custom
- **Schema Registry**
  - Analyzes events in your bus and infers the schema
  - Generates code so your app knows in advance how event data is structured
  - Schemas can be versioned
- **Resource-based policy:** manages permissions for a specific event bus
