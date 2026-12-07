# Data Studio

- The service is not present in GCP
- Is part of **G Suite**
- IAM is not applicable. Permissions in GCP will determine access to resources
- **Caching**
  - Query caching
    - Remembers queries issued by report components
    - When performing the same query, pulls from cache
    - If query cache cannot help, goes to prefetch cache
    - Cannot be turned off
  - Prefetch cache
    - Smart cache, predicts what might be requested
    - If prefetch cache cannot serve data, pulls from live data set
    - Only active for data sources that use owner's credentials for data access
    - Can be turned off
- Turn the caching off
  - Need to view ***fresh data*** from rapidly caching dataset
