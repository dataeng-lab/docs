# Command-line tools

The tools you use day to day: `gcloud` for most services, `gcloud storage` (or the older `gsutil`) for Cloud Storage, `bq` for BigQuery and `cbt` for Bigtable. All come with the Google Cloud CLI and are preinstalled in Cloud Shell.

## gcloud

```bash
# Sign in as yourself for gcloud commands
gcloud auth login

# Separate credentials used by client libraries and Terraform (Application Default Credentials)
gcloud auth application-default login

# Defaults so you don't repeat flags
gcloud config set project my-project
gcloud config set compute/region europe-west1
gcloud config set compute/zone europe-west1-b

# Named configurations to switch between projects or accounts
gcloud config configurations create prod
gcloud config configurations activate prod
gcloud config list
```

- `gcloud auth login` and `gcloud auth application-default login` are different: the first authenticates the CLI, the second creates credentials for your own code and Terraform.
- Useful flags: `--format=json|yaml|table(...)`, `--filter="status=RUNNING"`, `--project`, `--impersonate-service-account`.
- Example: `gcloud compute instances list --filter="zone:europe-west1-b" --format="table(name,status)"`.

## Cloud Storage: gcloud storage and gsutil

`gcloud storage` is the recommended CLI and is faster for large transfers. `gsutil` still works but is legacy.

```bash
gcloud storage buckets create gs://my-bucket --location=europe-west1
gcloud storage cp data.csv gs://my-bucket/raw/
gcloud storage ls gs://my-bucket/raw/
gcloud storage rsync ./local-dir gs://my-bucket/backup --recursive
```

## bq

```bash
# Create a dataset in a location
bq mk --dataset --location=EU my-project:names

# Load CSV files from Cloud Storage with an inline schema
bq load --source_format=CSV names.baby_names "gs://my-bucket/names/yob*.txt" \
  Name:STRING,Gender:STRING,Number:INTEGER

# Load Parquet (the schema comes from the files)
bq load --source_format=PARQUET names.events "gs://my-bucket/events/*.parquet"

# Query with standard SQL
bq query --use_legacy_sql=false \
  'SELECT Name, SUM(Number) AS total FROM names.baby_names GROUP BY Name ORDER BY total DESC LIMIT 10'

# Export a table to Cloud Storage (use a wildcard: one file is limited to 1 GB)
bq extract --destination_format=PARQUET names.baby_names "gs://my-bucket/export/baby_names-*.parquet"
```

Set `--use_legacy_sql=false` (or `use_legacy_sql = false` in `~/.bigqueryrc`): `bq` still defaults to legacy SQL in some versions.

## cbt (Bigtable)

```bash
# Default project and instance, so you can omit them
echo -e "project = my-project\ninstance = my-instance" > ~/.cbtrc

cbt createtable my-table
cbt createfamily my-table cf1
cbt set my-table r1 cf1:c1=test-value
cbt read my-table
cbt deletetable my-table
```

## Cloud Shell

A free, temporary VM in the browser with the CLIs, Terraform, kubectl and an editor preinstalled, authenticated as you. Only the 5 GB home directory persists between sessions.

## Client libraries and credentials

Client libraries (Python, Java, Go, Node.js...) find credentials through **Application Default Credentials (ADC)**, in this order:

1. The `GOOGLE_APPLICATION_CREDENTIALS` environment variable (a credential file, ideally a workload identity federation config rather than a key).
2. The credentials created by `gcloud auth application-default login`.
3. The service account attached to the resource the code runs on (VM, Cloud Run, GKE with Workload Identity), through the metadata server.

The same code then works on a laptop and in production without changes.

## Local emulators

`gcloud` can start local emulators for Pub/Sub, Firestore, Datastore mode, Bigtable and Spanner, useful in tests. Cloud Code adds Google Cloud support to VS Code and JetBrains IDEs.
