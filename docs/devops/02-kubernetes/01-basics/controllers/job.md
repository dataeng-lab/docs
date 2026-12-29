---
sidebar_position: 7
title: Job and CronJob
---

# Job and CronJob

A Deployment expects its Pods to run forever, and restarts them when they stop. A **Job** is for work that ends: a
migration, an export, a batch. It runs Pods until they succeed. A **CronJob** creates Jobs on a schedule.

## CronJob

```yaml title="cronjob.yaml"
apiVersion: batch/v1
kind: CronJob
metadata:
  name: daily-export
  namespace: dev
spec:
  schedule: "0 3 * * *"
  timeZone: Europe/Paris
  concurrencyPolicy: Forbid          # skip a run if the previous one isn't finished
  startingDeadlineSeconds: 600       # start up to 10 minutes late, then skip the run
  successfulJobsHistoryLimit: 3
  failedJobsHistoryLimit: 1
  jobTemplate:
    spec:
      backoffLimit: 2                # retries before the Job is marked as failed
      activeDeadlineSeconds: 3600    # give up after an hour
      ttlSecondsAfterFinished: 86400 # clean up a day after the end
      template:
        spec:
          restartPolicy: Never
          containers:
            - name: export
              image: busybox:1.36
              command: ["sh", "-c", "date; echo exporting"]
```

Without `timeZone`, the schedule follows the clock of the control plane, which is usually in UTC.

| `concurrencyPolicy` | If the previous run isn't finished |
|---|---|
| `Allow` (default) | Start another one next to it |
| `Forbid` | Skip this run |
| `Replace` | Stop the old run and start the new one |

```bash
kubectl create job --from=cronjob/daily-export manual-run -n dev    # run it now
kubectl logs job/manual-run -n dev
kubectl patch cronjob daily-export -n dev -p '{"spec":{"suspend":true}}'    # pause the schedule
```

In rare cases a CronJob can start twice for the same time, or not at all, so make the work **idempotent**: running it
again for the same day should replace the result, not add to it.

## Retries

`restartPolicy` says who retries:

- **`Never`:** the Job creates a new Pod for each attempt. The failed ones stay, so you can read their logs.
- **`OnFailure`:** the kubelet restarts the container in the same Pod. Lighter, but you may lose the logs.

The wait doubles after each failure: 10 seconds, 20, 40, up to six minutes. `backoffLimit` is 6 by default.

Not every failure deserves a retry. A `podFailurePolicy` can stop at once on a permanent error, and ignore the ones that
aren't your fault, such as a Spot node that disappears:

```yaml
spec:
  backoffLimit: 3
  podFailurePolicy:                  # needs restartPolicy: Never
    rules:
      - action: FailJob              # wrong arguments: retrying won't help
        onExitCodes:
          operator: In
          values: [2]
      - action: Ignore               # node drained or lost: doesn't count as a retry
        onPodConditions:
          - type: DisruptionTarget
```

For this to work, your program has to use distinct exit codes.

## Split the work

An **indexed** Job runs several Pods, each with its own number. This one processes the 12 months of a year, four at a
time:

```yaml title="indexed-job.yaml"
apiVersion: batch/v1
kind: Job
metadata:
  name: backfill-2025
  namespace: dev
spec:
  completionMode: Indexed
  completions: 12
  parallelism: 4
  template:
    spec:
      restartPolicy: Never
      containers:
        - name: backfill
          image: busybox:1.36
          command:
            - sh
            - -c
            - echo "processing month $((JOB_COMPLETION_INDEX + 1))"
```

If one month fails, only that one is retried.

## CronJob or orchestrator?

A CronJob is fine for one independent task. Move to an orchestrator such as Airflow when tasks
depend on each other, when you need to rerun past dates, or when someone has to see what ran and what failed. A CronJob
doesn't tell anyone that it failed: at the very least, add an alert on failed Jobs.
