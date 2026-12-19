\# Phase 6: Helm Chart and Deployment to EKS



\*\*Goal:\*\* Package the sample app as a Helm chart and deploy it to the EKS cluster created in Phase 2, reachable through an AWS load balancer.



\## What was built



| Item | File | Purpose |

|---|---|---|

| Chart metadata | `helm/app-chart/Chart.yaml` | Chart name and version |

| Default values | `helm/app-chart/values.yaml` | Replica count, image, service, probes, resource limits |

| Deployment | `helm/app-chart/templates/deployment.yaml` | Runs 2 pods with health probes and a hardened security context |

| Service | `helm/app-chart/templates/service.yaml` | Type `LoadBalancer`, public port 80 to container port 8080 |



\## Environment



| Item | Value |

|---|---|

| Cluster | `devsecops-eks` (Kubernetes 1.35, us-west-2) |

| Worker nodes | 2 × t3.medium, private subnets |

| Image | `664399087244.dkr.ecr.us-west-2.amazonaws.com/devsecops-sample-app:10` |

| Service address | `aaf7557919b01414691021719f5ef874-399690061.us-west-2.elb.amazonaws.com` |



\## Steps and commands



\### 1. Create the chart files



```powershell

cd C:\\projects\\ai-devsecops-cicd

New-Item -ItemType Directory -Force -Path helm\\app-chart\\templates

notepad helm\\app-chart\\Chart.yaml

notepad helm\\app-chart\\values.yaml

notepad helm\\app-chart\\templates\\deployment.yaml

notepad helm\\app-chart\\templates\\service.yaml

```



\*\*Purpose:\*\* Creates the chart metadata, the default values, and the two Kubernetes templates.



\### 2. Validate the chart without touching AWS



```powershell

helm lint helm\\app-chart

helm template devsecops-app helm\\app-chart

```



\*\*Result:\*\* `1 chart(s) linted, 0 chart(s) failed`. The templates rendered correctly.



\### 3. Connect kubectl to the cluster



```powershell

aws eks update-kubeconfig --region us-west-2 --name devsecops-eks

kubectl get nodes

```



\*\*Result:\*\* Both worker nodes showed `Ready`.



\### 4. Find the latest image tag



The Jenkins build output shows the tag in the last line (`Pipeline passed. Image pushed: ...:N`). ECR lists the tags that exist:



```powershell

aws ecr list-images --region us-west-2 --repository-name devsecops-sample-app --query "imageIds\[?imageTag!=null].imageTag" --output text

```



\*\*Result:\*\* Tags 1 to 4 and 6 to 10 existed. \*\*Tag 5 was missing\*\* because that build failed before its push. Tag 10 was deployed.



\### 5. Deploy with Helm



```powershell

helm upgrade --install devsecops-app helm\\app-chart --set image.tag=10 --wait --timeout 5m

```



\*\*Result:\*\* `STATUS: deployed`, revision 3.



\### 6. Check the pods and the service



```powershell

kubectl get pods

kubectl get svc devsecops-sample-app

```



\*\*Result:\*\* Two pods showed `1/1 Running`. The service received an external hostname from AWS.



\### 7. Test the endpoints



```powershell

curl.exe http://aaf7557919b01414691021719f5ef874-399690061.us-west-2.elb.amazonaws.com/health

curl.exe "http://aaf7557919b01414691021719f5ef874-399690061.us-west-2.elb.amazonaws.com/greet?name=Aditya"

```



\*\*Result:\*\*

\- `{"status":"UP"}`

\- `{"message":"Hello, Aditya!"}`



\## Issues faced and fixes



| Issue | Cause | Fix |

|---|---|---|

| `ImagePullBackOff` on tag 5 | The build that should have pushed tag 5 failed earlier, so the image never reached ECR | Confirmed with `aws ecr list-images`, then deployed tag 10 |

| Deployment timed out with `Available: 0/2` | Pods couldn't pull the missing image | Changed the tag to one that exists |

| `CreateContainerConfigError`: "runAsNonRoot and image has non-numeric user (app)" | Kubernetes can't verify that a named user is non-root | Added `runAsUser: 10001` to the pod security context |

| Deployment timed out with `Updated: 1/2` | The second pod was still failing with the same error | Redeployed after the security context change; both pods became ready |



\## Security settings in the chart



\- `runAsNonRoot: true` and `runAsUser: 10001`: the container cannot run as root.

\- `seccompProfile: RuntimeDefault`: applies the default syscall filter.

\- `allowPrivilegeEscalation: false` and `capabilities.drop: ALL`: removes Linux capabilities the app doesn't need.



\## Known limitations



\- The Dockerfile creates a named user (`app`), while the chart sets the numeric UID. A future improvement is to set the numeric UID in the Dockerfile too, so the image is self-describing.

\- The service is a public load balancer on HTTP port 80. Production would use HTTPS through an ingress with a TLS certificate.

\- The chart's default image tag is `latest`, but the deploy command always sets an explicit tag. The pipeline should pass the build tag, which will be added in the deployment stage.



\## Verification checklist



\- \[x] `helm lint` passes

\- \[x] Both pods are `1/1 Running`

\- \[x] `/health` returns `UP`

\- \[x] `/greet` returns the expected message



\## Next phase



Phase 7: Prometheus and Grafana monitoring, then the README.

