\# AI-Powered DevSecOps CI/CD Platform



!\[Jenkins](https://img.shields.io/badge/Jenkins-pipeline-D24939?logo=jenkins\&logoColor=white)

!\[SonarQube](https://img.shields.io/badge/SonarQube-quality%20gate-4E9BCD?logo=sonarqube\&logoColor=white)

!\[Trivy](https://img.shields.io/badge/Trivy-image%20scan-1904DA?logo=aqua\&logoColor=white)

!\[AWS](https://img.shields.io/badge/AWS-EKS%20%7C%20ECR%20%7C%20EC2-FF9900?logo=amazonaws\&logoColor=white)

!\[Terraform](https://img.shields.io/badge/Terraform-IaC-7B42BC?logo=terraform\&logoColor=white)

!\[Helm](https://img.shields.io/badge/Helm-deployment-0F1689?logo=helm\&logoColor=white)



An intelligent CI/CD pipeline on AWS. Every push is built, tested, analyzed for code quality, scanned for container vulnerabilities, explained by an LLM, and deployed to Kubernetes only when the security policy passes.



\*\*Problem:\*\* teams need faster releases without shipping known security issues. Security checks that only produce reports get ignored, so this project makes them gates, with the rules kept in version-controlled config.



\## Architecture



```

Developer ──push──▶ GitHub ──webhook──▶ Jenkins (EC2)

&#x20;                                         │

&#x20;          ┌──────────────────────────────┼─────────────────────────────┐

&#x20;          ▼                              ▼                             ▼

&#x20;  Maven build + JUnit         SonarQube quality gate          Docker build

&#x20;                                                                       │

&#x20;                                                             Trivy scan (policy gate)

&#x20;                                                                       │

&#x20;                                                   AI analysis (Gemini) → ai-report.md

&#x20;                                                                       │

&#x20;                                                         Push to ECR ──▶ Helm ──▶ EKS

&#x20;                                                                                   │

&#x20;                                                                Prometheus + Grafana

```



\## What it does



| Stage | Tool | Result |

|---|---|---|

| Build and test | Maven, JUnit 5 | 4 unit tests run on every build |

| Code quality | SonarQube | Quality gate must pass (`waitForQualityGate`) |

| Image build | Docker | Multi-stage image, non-root user |

| Vulnerability scan | Trivy | \*\*CRITICAL findings fail the build\*\*; HIGH findings are reported |

| AI explanation | Gemini API | Explains findings and suggests fixes; falls back to raw findings if the API is unavailable |

| Registry | Amazon ECR | Immutable tags, scan on push |

| Deployment | Helm on EKS | 2 replicas, health probes, hardened security context |

| Monitoring | Prometheus, Grafana | Pod and node CPU and memory dashboards |



\## Screenshots



\*\*Pipeline: all stages green (build 8)\*\*

!\[Jenkins stages](docs/screenshots/jenkins-stages.png)



\*\*SonarQube quality gate: Passed\*\*

!\[SonarQube gate](docs/screenshots/sonarqube-gate.png)



\*\*Trivy policy gate: CRITICAL = 0, build continues\*\*

!\[Trivy gate](docs/screenshots/trivy-gate.png)



\*\*AI analysis report\*\*

!\[AI report](docs/screenshots/ai-report.png)



\*\*Grafana: sample app pods in the default namespace\*\*

!\[Grafana pods](docs/screenshots/grafana-pods.png)



\## Security policy



Thresholds live in \[`policies/policy.yaml`](policies/policy.yaml), not in the Jenkinsfile:



```yaml

trivy:

&#x20; fail\_on\_severity: CRITICAL

&#x20; report\_severity: HIGH

&#x20; ignore\_unfixed: true

```



Changing the policy changes the gate without editing the pipeline.



\## Tech stack



AWS (EKS, ECR, EC2, VPC, IAM) · Terraform · Jenkins · GitHub · Maven · Java 17 · Docker · SonarQube · Trivy · Python · Gemini API · Kubernetes · Helm · Prometheus · Grafana



\## Repository layout



```

app/              Java sample app and unit tests

ai-analyzer/      Python: reads Trivy JSON, calls Gemini, writes ai-report.md

terraform/        VPC, EKS, ECR, EC2 (Jenkins + SonarQube), IAM role

jenkins/          Jenkinsfile

helm/app-chart/   Helm chart for the deployed app

monitoring/       kube-prometheus-stack values

policies/         Security gate thresholds

docs/             Phase documents and screenshots

```



\## How to reproduce



The full steps are in `docs/`. In short:



1\. `cd terraform \&\& terraform init \&\& terraform apply -var="allowed\_cidr=<your-ip>/32"`

2\. Unlock Jenkins on the EC2 instance, add the `sonar-token` and `gemini-api-key` credentials, and create a SonarQube server named `sonarqube-local`.

3\. Create the pipeline job from `jenkins/Jenkinsfile` on `main`.

4\. `aws eks update-kubeconfig --region us-west-2 --name devsecops-eks`, then `helm upgrade --install devsecops-app helm/app-chart --set image.tag=<tag>`.

5\. `helm upgrade --install monitoring prometheus-community/kube-prometheus-stack -n monitoring -f monitoring/values.yaml`



Destroy the environment when finished with `terraform destroy`. EKS, EC2, and the load balancer bill while they run.



\## Documentation



\- \[Phase 1: Sample app](docs/phase1-sample-app.md)

\- \[Phase 5: AI analyzer](docs/phase5-ai-analyzer.md)

\- \[Phase 6: EKS deployment](docs/phase6-eks-deployment.md)



\## Known limitations



\- \*\*The AI step depends on a free-tier API.\*\* During testing, Gemini returned timeouts and 503 errors. The pipeline writes the raw findings and continues, and the security gate doesn't depend on the AI. The report labels which path ran.

\- \*\*The AI only explains Trivy findings.\*\* It doesn't yet analyze build failures or SonarQube issues.

\- \*\*HIGH findings don't block deployment.\*\* The policy blocks only CRITICAL. The current image has 19 HIGH findings in the Alpine base packages, which have fixes available. Upgrading the base image is the next step.

\- \*\*The Dockerfile's user is named, not numeric.\*\* The Helm chart sets `runAsUser: 10001` so Kubernetes can verify the container isn't root. Setting the numeric UID in the Dockerfile too is a future improvement.

\- \*\*Service is HTTP only.\*\* The load balancer serves port 80. Production would add an ingress with TLS.

\- \*\*Manual approval isn't wired yet.\*\* `policy.yaml` declares `require\_manual\_approval: true`, but the deployment stage runs from the command line, not from Jenkins. Adding a Jenkins `input` step is planned.

\- \*\*The EC2 bootstrap script needs a fix.\*\* Its `user\_data` installs `awscli` with apt, which fails on Ubuntu 24.04. Jenkins was installed by hand after that failure. The script should install the AWS CLI with pip or the official installer.

\- \*\*Monitoring shows resource metrics only.\*\* The sample app doesn't export request metrics, so there's no request-rate or latency dashboard.



\## Future work



\- Upgrade the Alpine base image to clear the HIGH findings, then tighten the policy to fail on HIGH

\- Add a Jenkins approval gate before the Helm deploy stage

\- Fix the EC2 bootstrap script and pin the Ubuntu AMI

\- Add image signing with Cosign and pod identity with IRSA

\- Move secrets into AWS Secrets Manager

\- Add a DAST scan against the deployed app

