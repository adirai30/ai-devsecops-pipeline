\# AI-Powered DevSecOps CI/CD Platform



\*\*Shift-left security pipeline on AWS\*\* with policy-as-code vulnerability gating, SonarQube quality gates, container image scanning, LLM-assisted vulnerability triage, and Kubernetes deployment on Amazon EKS.



!\[Jenkins](https://img.shields.io/badge/Jenkins-CI%2FCD-D24939?logo=jenkins\&logoColor=white)

!\[SonarQube](https://img.shields.io/badge/SonarQube-Quality%20Gate-4E9BCD?logo=sonarqube\&logoColor=white)

!\[Trivy](https://img.shields.io/badge/Trivy-Image%20Scanning-1904DA?logo=aqua\&logoColor=white)

!\[AWS](https://img.shields.io/badge/AWS-EKS%20%7C%20ECR%20%7C%20EC2-FF9900?logo=amazonaws\&logoColor=white)

!\[Terraform](https://img.shields.io/badge/Terraform-Infrastructure%20as%20Code-7B42BC?logo=terraform\&logoColor=white)

!\[Kubernetes](https://img.shields.io/badge/Kubernetes-Helm-326CE5?logo=kubernetes\&logoColor=white)

!\[Gemini](https://img.shields.io/badge/Gemini-LLM%20Analysis-8E75B2?logo=googlegemini\&logoColor=white)



\---



\## Overview



Security scanners produce long reports that developers often ignore. This project turns security checks into \*\*release gates\*\* and uses an LLM to explain the findings in plain language.



Every push to `main` runs through the pipeline:



\- Compiles and tests the code

\- Checks code quality against a SonarQube quality gate

\- Builds a container image and scans it for vulnerabilities

\- \*\*Blocks the build\*\* when a CRITICAL vulnerability is found, using thresholds defined in version-controlled policy

\- Sends the scan results to an LLM, which writes a remediation report

\- Pushes the image to Amazon ECR with an immutable tag

\- Deploys to Amazon EKS with Helm, and monitors the running pods with Prometheus and Grafana



\## Architecture



```mermaid

flowchart LR

&#x20;   Dev\[Developer] -->|git push| GH\[GitHub]

&#x20;   GH -->|webhook| JK\[Jenkins on EC2]

&#x20;   JK --> MVN\[Maven build and JUnit tests]

&#x20;   MVN --> SQ\[SonarQube quality gate]

&#x20;   SQ --> DKR\[Docker image build]

&#x20;   DKR --> TRV\[Trivy scan - policy gate]

&#x20;   TRV --> AI\[Gemini analysis - ai-report.md]

&#x20;   AI --> ECR\[Amazon ECR - immutable tags]

&#x20;   ECR --> HELM\[Helm release - manual today]

&#x20;   HELM --> EKS\[Amazon EKS - 2 worker nodes]

&#x20;   EKS --> MON\[Prometheus and Grafana]

```



The network is a VPC with public subnets for the Jenkins and SonarQube host and private subnets for the EKS worker nodes. A single NAT gateway handles outbound traffic.



\## Key features



| Capability | Implementation |

|---|---|

| \*\*Policy-as-code security gate\*\* | Thresholds in `policies/policy.yaml` drive the Trivy stage. Changing a rule doesn't require editing the pipeline. |

| \*\*Code quality gate\*\* | Jenkins waits for the SonarQube result with `waitForQualityGate` and fails the build when the gate is red. |

| \*\*Container image scanning\*\* | Trivy scans the built image. CRITICAL findings block the build. HIGH findings are reported. |

| \*\*LLM-assisted triage\*\* | Gemini groups the findings by component, explains the risk for a Java service, and suggests fixes. |

| \*\*Resilient AI step\*\* | Three attempts with backoff and a 120-second timeout. If the API is unavailable, the pipeline writes the raw findings and continues. |

| \*\*Immutable image tags\*\* | ECR rejects overwritten tags. Each image is tagged with the Jenkins job and build number. |

| \*\*Infrastructure as code\*\* | Terraform provisions the VPC, EKS cluster, managed node group, ECR repository, EC2 host, and IAM instance role. |

| \*\*Least-privilege CI access\*\* | Jenkins pushes to ECR through the EC2 instance role. No AWS access keys are stored in Jenkins. |

| \*\*Secrets handling\*\* | SonarQube and Gemini credentials live in Jenkins credentials, never in the repository. |

| \*\*Hardened Kubernetes workload\*\* | Non-root user, `RuntimeDefault` seccomp profile, no privilege escalation, all Linux capabilities dropped, resource limits, and HTTP readiness and liveness probes. |

| \*\*Observability\*\* | kube-prometheus-stack with pod and node dashboards in Grafana. |



\## Pipeline stages



| # | Stage | Tool | Outcome |

|---|---|---|---|

| 1 | Checkout | Git | Pulls the commit that triggered the build |

| 2 | Build and test | Maven, JUnit 5 | 4 unit tests run on every build |

| 3 | SonarQube analysis | SonarQube Scanner for Maven | Sends code metrics to the server |

| 4 | Quality gate | SonarQube webhook | Fails the build if the gate is red |

| 5 | Docker build | Docker | Multi-stage build, runtime on a slim JRE image |

| 6 | Trivy scan (policy gate) | Trivy 0.58.1 | Reports HIGH, blocks on CRITICAL |

| 7 | AI analysis | Python, Gemini API | Writes `ai-report.md` and archives it with the build |

| 8 | Push to ECR | AWS CLI, Docker | Pushes the image with an immutable tag |



Build 8 passed all eight stages end to end.



\## Security policy



```yaml

trivy:

&#x20; fail\_on\_severity: CRITICAL    # build fails on any CRITICAL finding

&#x20; report\_severity: HIGH         # HIGH findings are reported, not blocking

&#x20; ignore\_unfixed: true          # skip findings that have no fix yet

```



The policy is a deliberate trade-off. Blocking on HIGH would stop this image today, because its Alpine base packages have 19 open HIGH findings with fixes available. The next step is to rebase on a patched base image, then tighten the threshold.



\## Screenshots



\*\*Pipeline: all stages green (build 8)\*\*

!\[Jenkins stage view](docs/screenshots/jenkins-stages.png)



\*\*SonarQube quality gate: Passed\*\*

!\[SonarQube quality gate](docs/screenshots/sonarqube-gate.png)



\*\*Trivy policy gate: CRITICAL = 0, build continues\*\*

!\[Trivy policy gate](docs/screenshots/trivy-gate.png)



\*\*AI analysis report\*\*

!\[AI analysis report](docs/screenshots/ai-report.png)



\*\*Grafana: sample application pods in the default namespace\*\*

!\[Grafana pod metrics](docs/screenshots/grafana-pods.png)



\## Challenges and solutions



Most of the real learning came from the failures below. Each one is a problem a production team would hit too.



| # | Problem | Root cause | Solution |

|---|---|---|---|

| 1 | Java and Maven not found after install | Install folders weren't on PATH, and machine-wide variables were blocked by permissions | Set `JAVA\_HOME` and `Path` per session; extracted Maven manually to `C:\\tools` after the winget package wasn't available |

| 2 | `docker build` could not find `Dockerfile` | Notepad saved the file as `Dockerfile.txt` | Renamed the file and checked with `Get-ChildItem -Force` |

| 3 | EKS node group creation failed on Kubernetes 1.31 | That version wasn't supported for managed node groups in `us-west-2` | Listed supported versions with `aws eks describe-cluster-versions`, destroyed the partial cluster, and recreated it on 1.35 |

| 4 | EC2 instance had no public IP | The subnet didn't auto-assign public addresses | Added `associate\_public\_ip\_address = true` |

| 5 | Jenkins and SonarQube unreachable after my laptop's IP changed | The security group allowed only the IP set at deploy time | Updated `allowed\_cidr` through Terraform, so the access rule stayed scoped to one address |

| 6 | Server replaced unexpectedly, and Jenkins data lost | An updated Ubuntu AMI forced Terraform to replace the instance | Rebuilt Jenkins, credentials, and the job; documented the need to pin the AMI |

| 7 | EC2 bootstrap script stopped at `awscli` | Ubuntu 24.04 has no `awscli` apt package, so cloud-init failed before Docker started | Started the containers manually; the script still needs a fix (see Known limitations) |

| 8 | Pipeline failed with `docker: not found` | The Jenkins container had no Docker CLI, so the Docker agent couldn't start | Installed Docker CLI, Maven, Python, and AWS CLI in the container and ran stages directly on it |

| 9 | SonarQube scanner rejected Java 17 | Current scanner versions require Java 21 | Installed Temurin 21 in the container and used it only for the SonarQube stage, leaving the build on Java 17 |

| 10 | Pipeline syntax error on `timestamps()` | Jenkins declarative options don't include that step | Removed the option |

| 11 | Build kept running an old commit | An earlier log was mistaken for the newest build | Checked the revision hash in Console Output to confirm the commit |

| 12 | Quality gate timed out, then rejected the webhook | SonarQube blocks webhooks to private addresses by default | Allowed `172.17.0.0/16` in SonarQube's webhook settings, then created the webhook |

| 13 | Push failed with "tag is immutable" | Build numbers restarted on the new server and reused tags that already existed in ECR | Tagged images with `BUILD\_TAG` (job name plus build number), so tags never repeat |

| 14 | Gemini returned 404 for model names | Model names change, and the key didn't support the first choices | Switched to the `gemini-flash-latest` alias |

| 15 | Gemini timed out or returned 503 | The free-tier service was busy at times | Added three attempts with backoff and a 120-second timeout; the pipeline falls back to raw findings if all fail |

| 16 | Kubernetes pods stuck in `ImagePullBackOff` | Tag 5 was never pushed, because that build failed before the push | Listed the real ECR tags with `aws ecr list-images` and deployed one that existed |

| 17 | Pods failed with `CreateContainerConfigError` | `runAsNonRoot` requires a numeric user, and the image used a named user | Set `runAsUser: 10001` in the chart |

| 18 | Grafana restarted repeatedly | The container was OOMKilled at its 256Mi memory limit | Read the reason with `kubectl describe pod`, then raised the limit to 512Mi |

| 19 | Port forward to Grafana kept dropping | The pod had restarted, so the forward pointed at a removed container | Confirmed the pod was stable before reopening the forward |

| 20 | Scanner reported 19 HIGH findings | The Alpine base packages had unpatched fixes | Chose a policy that blocks CRITICAL only, and documented the decision with a plan to rebase |



\*\*Key lessons\*\*



\- Check the exact error before retrying. Rebuilding without a change repeats the failure.

\- Keep credentials out of Git, chat, and logs. Store them in the password manager or Jenkins credentials.

\- Pin versions for infrastructure, images, and tools so a rebuild behaves the same way.

\- Treat external APIs as unreliable. Retries and a documented fallback keep the pipeline useful when they fail.

\- Make security gates depend only on local, deterministic checks, not on an optional AI service.



\## Known limitations



| Area | Limitation | Planned improvement |

|---|---|---|

| AI analysis | Depends on a free-tier API. During testing it returned timeouts and 503 errors, and the pipeline fell back to raw findings. | Add a second LLM provider and cache the last good report |

| AI scope | Analyzes Trivy findings only, not build failures or SonarQube issues | Extend the prompt to include build logs and SonarQube results |

| Image vulnerabilities | 19 HIGH findings in the Alpine base packages; the policy blocks only CRITICAL | Rebase on a patched base image, then fail on HIGH |

| Deployment | Helm deploys run from the command line, not from Jenkins | Add a Jenkins approval stage before the Helm step |

| User identity | The Dockerfile creates a named user; the Kubernetes manifest sets numeric UID `10001` | Set the numeric UID in the Dockerfile as well |

| Transport | The load balancer serves HTTP on port 80 | Add an ingress controller with TLS |

| Bootstrap | The EC2 startup script installs `awscli` with apt, which fails on Ubuntu 24.04. Jenkins was configured manually after that failure. | Install the AWS CLI with pip or the official installer, and pin the AMI |

| Monitoring | Dashboards show CPU and memory only. The sample app doesn't export request metrics. | Instrument the app with a Micrometer endpoint and add request dashboards |



\## Future work



\- Rebase the image on a patched base and tighten the policy to fail on HIGH

\- Add a Jenkins approval gate before the Helm deploy

\- Sign images with Cosign and generate an SBOM with Syft

\- Use IAM Roles for Service Accounts (IRSA) for pod-level AWS permissions

\- Move secrets into AWS Secrets Manager

\- Add a DAST scan against the deployed service with OWASP ZAP



\## Repository structure



```

ai-devsecops-pipeline/

├── app/                  Java sample service and unit tests

├── ai-analyzer/          Python analyzer: reads Trivy JSON, calls Gemini

├── helm/app-chart/       Helm chart: Deployment, Service, values

├── jenkins/Jenkinsfile   Declarative pipeline definition

├── monitoring/           kube-prometheus-stack values

├── policies/policy.yaml  Security gate thresholds

├── terraform/            VPC, EKS, ECR, EC2, IAM role

├── docs/                 Phase documentation and screenshots

└── Dockerfile            Multi-stage image build

```



\## Reproducing the environment



Full instructions are in the `docs/` folder. In outline:



1\. \*\*Provision infrastructure\*\*

&#x20;  ```bash

&#x20;  cd terraform

&#x20;  terraform init

&#x20;  terraform apply -var="allowed\_cidr=<your-public-ip>/32"

&#x20;  ```

2\. \*\*Configure Jenkins\*\* on the EC2 host: unlock it, install the plugins, and add the `sonar-token` and `gemini-api-key` credentials. Create a SonarQube server named `sonarqube-local` and a webhook that points back to Jenkins.

3\. \*\*Create the pipeline job\*\* from `jenkins/Jenkinsfile` on the `main` branch.

4\. \*\*Deploy to EKS\*\*

&#x20;  ```bash

&#x20;  aws eks update-kubeconfig --region us-west-2 --name devsecops-eks

&#x20;  helm upgrade --install devsecops-app helm/app-chart --set image.tag=<image-tag> --wait

&#x20;  ```

5\. \*\*Install monitoring\*\*

&#x20;  ```bash

&#x20;  helm upgrade --install monitoring prometheus-community/kube-prometheus-stack \\

&#x20;    --namespace monitoring --create-namespace -f monitoring/values.yaml

&#x20;  ```



Tear down the environment with `terraform destroy` when finished. EKS, EC2, NAT Gateway, and the load balancer all bill while running.



\## Documentation



\- \[Phase 1: Sample application](docs/phase1-sample-app.md)

\- \[Phase 5: AI analyzer](docs/phase5-ai-analyzer.md)

\- \[Phase 6: EKS deployment](docs/phase6-eks-deployment.md)

\- \[Security policy](policies/policy.yaml)



\## Author



\*\*Aditya Rai\*\*, DevOps and Cloud Engineer

GitHub: \[@adirai30](https://github.com/adirai30) · LinkedIn: \[aditya-rai30--aws](https://linkedin.com/in/aditya-rai30--aws)

