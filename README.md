# CI/CD Pipeline: GitHub → Jenkins → Test → Build → AWS ECR

A Jenkins pipeline that runs on every `git push`. It tests a small Flask app, builds a Docker image, tags it with the Git commit ID and pushes it to Amazon ECR. If a test fails, the pipeline stops before anything is built or pushed.

## Pipeline

```mermaid
flowchart LR
    A[git push] --> B[GitHub webhook]
    B --> C[Jenkins]
    C --> D[Checkout]
    D --> E[Test<br/>pytest]
    E -->|pass| F[Build image]
    E -->|fail| X[Stop: nothing pushed]
    F --> G[Tag with commit ID<br/>and push]
    G --> H[(AWS ECR<br/>project1-app)]
```

## Stages

| Stage | What it does |
|---|---|
| Checkout | Pulls the commit and stores the short commit ID (`git rev-parse --short HEAD`) |
| Test | Creates a virtualenv, installs `requirements.txt` and `pytest`, runs the tests |
| Build image | `docker build -t project1-app:<commit-id> project1-docker` |
| Tag and push | Logs in to ECR, tags the image `<registry>/project1-app:<commit-id>` and pushes it |
| Post (always) | `docker logout` from ECR |

## Setup

- **Jenkins** runs in Docker (`localhost:9090`) from a custom image that includes the AWS CLI, Docker and Python.
- **Webhook:** GitHub sends push events to Jenkins through an ngrok tunnel. The job uses the "GitHub hook trigger for GITScm polling" option.
- **AWS:** ECR repository `project1-app` in `ap-south-1`.
- **Least privilege:** Jenkins uses a dedicated IAM user (`jenkins-ecr`) that can only push to ECR. Its keys are stored as a Jenkins credential (`aws-ecr`), never in the repo.
- **Cost guard:** an AWS budget alert is set at $5.

## Proof it works

Four builds, each from a real `git push`:

| Build | Commit | Result | What happened |
|---|---|---|---|
| #1 | `e09b511` | Green | First full run: test, build, push |
| #2 | `3518fcf` | Green | Started automatically by the GitHub webhook |
| #3 | `c895d0c` | **Red** | A test was broken on purpose. The Test stage failed, and Build and Push were skipped |
| #4 | `5189796` | Green | Test restored. Image built and pushed |

ECR contains `e09b511`, `3518fcf` and `5189796`. There is no `c895d0c`, because the broken commit never reached the registry.

### Jenkins stage view (red build stops before the push)

![Jenkins stages](docs/stages-red-green.png)

### Images in ECR, tagged by commit ID

![ECR images](docs/ecr-images.png)

## Repository layout

```
project1-docker/      Flask app, tests, Dockerfile, Jenkinsfile
project2-jenkins/     Dockerfile for the Jenkins image
docs/                 Screenshots
```

## Possible next steps

- Deploy the pushed image automatically (for example to ECS or EC2)
- Replace the ngrok tunnel with a stable public endpoint
- Add an ECR lifecycle policy to remove old images
