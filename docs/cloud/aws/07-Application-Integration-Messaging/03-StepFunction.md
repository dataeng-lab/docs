# AWS Step Functions

Step Functions runs workflows as **state machines**. You describe the steps, branches, retries and error handling in JSON (Amazon States Language) or in the visual editor, and the service keeps track of state between steps. Use it when a process has several steps that call different services and you'd otherwise write that coordination yourself.

## Standard vs Express

| | Standard | Express |
|---|---|---|
| Max duration | 1 year | 5 minutes |
| Execution semantics | Exactly once | At least once (async) or at most once (sync) |
| Pricing | Per state transition | Per request and duration |
| Execution history | Kept and visible in the console | Sent to CloudWatch Logs |
| Good for | Long-running jobs, human approval, ETL | High-volume, short event processing |

## State types

- **Task**: does the work (call Lambda, start a Glue job, call almost any AWS API through SDK integrations).
- **Choice**: branch on input values.
- **Parallel**: run branches at the same time and wait for all of them.
- **Map**: run the same steps for each item in an array. **Distributed Map** runs up to thousands of child executions in parallel over large datasets, such as every object under an S3 prefix.
- **Wait**: pause for a duration or until a timestamp.
- **Pass**: pass or reshape data; useful for testing.
- **Succeed** / **Fail**: end the execution.

## Integration patterns

| Pattern | Suffix | Behavior |
|---|---|---|
| Request-response | (none) | Call the service and move on immediately |
| Run a job | `.sync` | Start a job (Glue, Batch, ECS, EMR, another state machine) and wait until it finishes |
| Wait for callback | `.waitForTaskToken` | Pass a token out, pause until something calls `SendTaskSuccess` or `SendTaskFailure` (human approval, external system) |

## Error handling

- **Retry**: per state, by error name, with interval, backoff rate, max attempts and jitter.
- **Catch**: when retries are exhausted, go to a fallback state (send an alert, clean up).
- Built-in errors such as `States.Timeout`, `States.TaskFailed` and `States.ALL` let you match broadly or narrowly.

## Data handling

- Each state receives JSON input and produces JSON output.
- Use JSONata (added in 2024) or the older JSONPath fields (`InputPath`, `Parameters`, `ResultSelector`, `ResultPath`, `OutputPath`) to select and reshape data between states.
- Payloads passed between states have a size limit. Store large data in S3 and pass the object key instead.

## Example: a small ETL pipeline

1. Task: start a Glue job with `.sync` and wait for it.
2. Task: start the Glue crawler to update partitions.
3. Task: run an Athena query with `.sync` to build a summary table.
4. Catch on any step: publish to an SNS topic and fail.

For broader orchestration options (MWAA, Glue workflows), see [Workflow orchestration](../06-Analysis-Bigdata/08-orchestration.md).
