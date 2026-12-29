1. **Codebase**
   - Git repo per application
   - An app should have its own git repo and should not share this repo with any other apps
2. **Dependencies**
   - App should always explicitly declare all its dependencies (using a tool like Maven); it doesn't assume
     that the dependencies will be available at system level
3. **Configurations**
   - App should externalize all configurations that vary between deployments
   - Storage of configuration in environment
4. **Backing services**
   - Treat all backing services as attached resources
   - No code change is needed when the service changes
5. **Build, Release, Run**
   - Separate the process of converting the codebase into a running application
   - Build: compile the code and create a Docker image
   - Release: push the image to a registry
   - Run: pull the image and run it in the container
6. **Process - Stateless Apps**
   - Any data that needs to persist must be in backing services like a database in order to allow scaling out
     the application
7. **Port binding**
8. **Concurrency**
9. **Disposability**
   - Maximize robustness with fast startup and graceful shutdown
   - If the application is under increasing load, we should be able to start and stop the application
     rapidly to scale up and scale down
10. **Dev / Prod parity**
    - Keep the gap between environments as minimal as possible
    - A containerized application is expected to behave the same, no matter where we run it (use Docker)
11. **Logs**
    - Publish logs as event streams
12. **Admin process**
    - Keep admin scripts together with the app codebase
