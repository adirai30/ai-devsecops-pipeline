\# Phase 1: Sample Application



\*\*Goal:\*\* Build a small Java service with a health endpoint, a greeting endpoint, unit tests, and a Docker image. Phase 1 gives the CI/CD pipeline something to build, test, scan, and deploy.



\## What was built



| Item | File | Purpose |

|---|---|---|

| Maven build | `app/pom.xml` | Defines Java 17, JUnit 5, and the jar name `app.jar` |

| Name cleaner | `app/src/main/java/com/example/app/Greeter.java` | Builds the greeting and removes unsafe characters |

| HTTP server | `app/src/main/java/com/example/app/App.java` | Serves `/health` and `/greet` on port 8080 |

| Unit tests | `app/src/test/java/com/example/app/GreeterTest.java` | Four tests for the greeting logic |

| Container image | `Dockerfile` | Multi-stage build: Maven builds and tests, then a slim JRE runs the app as a non-root user |



\## Environment used



| Tool | Version |

|---|---|

| OS | Windows 11 |

| AWS CLI | 2.44.0 |

| Java (Temurin) | 17.0.21.1 |

| Maven | 3.10.3 |

| Docker | 29.10.2 |

| Git | 2.52.0 |

| Helm | 4.3.3 |

| kubectl | 1.36.1 (client) |

| Terraform | 1.17.3 |



\## Steps and commands



\### 1. Create the Java folders



```powershell

New-Item -ItemType Directory -Force -Path app\\src\\main\\java\\com\\example\\app, app\\src\\test\\java\\com\\example\\app

```



\*\*Result:\*\* Source and test folders created under `app\\src`.



\### 2. Create `app/pom.xml`



```powershell

notepad app\\pom.xml

```



\*\*Purpose:\*\* Declares the project coordinates, Java release 17, JUnit 5 for tests, and the main class `com.example.app.App`.



\### 3. Create `Greeter.java`



```powershell

notepad app\\src\\main\\java\\com\\example\\app\\Greeter.java

```



\*\*Purpose:\*\* `Greeter.greet(name)` returns `Hello, <name>!`. It strips anything except letters, digits, and spaces so the output is safe to place in JSON. Blank or null input returns `Hello, World!`.



\### 4. Create `App.java`



```powershell

notepad app\\src\\main\\java\\com\\example\\app\\App.java

```



\*\*Purpose:\*\* Starts an HTTP server on the port in the `PORT` environment variable (default 8080).

\- `GET /health` returns `{"status":"UP"}`.

\- `GET /greet?name=...` returns `{"message":"Hello, ...!"}`.



\### 5. Create `GreeterTest.java`



```powershell

notepad app\\src\\test\\java\\com\\example\\app\\GreeterTest.java

```



\*\*Purpose:\*\* Four tests: a normal name, a missing name, a blank name, and an input containing HTML tags.



\### 6. Run the unit tests



```powershell

cd C:\\projects\\ai-devsecops-cicd\\app

$env:JAVA\_HOME = "C:\\Program Files\\Eclipse Adoptium\\jdk-17.0.21.10002-hotspot"

$env:M2\_HOME = "C:\\tools\\apache-maven-3.10.3"

$env:Path = "$env:JAVA\_HOME\\bin;$env:M2\_HOME\\bin;$env:Path"

mvn clean test

```



\*\*Result:\*\* `Tests run: 4, Failures: 0, Errors: 0, Skipped: 0` and `BUILD SUCCESS`.



\*\*Note:\*\* The `$env:` lines set Java and Maven for the current PowerShell window only.



\### 7. Create the Dockerfile



```powershell

cd C:\\projects\\ai-devsecops-cicd

notepad Dockerfile

```



\*\*Note:\*\* Notepad saved the file as `Dockerfile.txt`, so it was renamed:



```powershell

Rename-Item Dockerfile.txt Dockerfile

```



\*\*Purpose:\*\* Stage 1 uses a Maven image to run `mvn clean package`, which compiles the code and runs the tests. Stage 2 copies `app.jar` into a small Java 17 runtime image and runs it as a non-root user.



\### 8. Build the image



```powershell

docker build -t devsecops-sample-app:local .

```



\*\*Result:\*\* Image `docker.io/library/devsecops-sample-app:local` built successfully.



\### 9. Run the container and test the endpoints



```powershell

docker run -d --name sample-app -p 8080:8080 devsecops-sample-app:local

curl.exe http://localhost:8080/health

curl.exe "http://localhost:8080/greet?name=Aditya"

```



\*\*Result:\*\*

\- `{"status":"UP"}`

\- `{"message":"Hello, Aditya!"}`



\### 10. Stop and remove the container



```powershell

docker stop sample-app

docker rm sample-app

```



\*\*Purpose:\*\* Frees port 8080 for later steps.



\## Verification checklist



\- \[x] `mvn clean test` passes with 4 tests

\- \[x] `docker build` completes

\- \[x] `/health` returns `UP`

\- \[x] `/greet` returns a cleaned greeting



\## Issues faced and fixes



| Issue | Cause | Fix |

|---|---|---|

| `java` and `mvn` not recognized after install | PATH not updated in the current window | Set `JAVA\_HOME`, `M2\_HOME`, and `Path` for the session. Machine-wide changes were blocked by permissions. |

| `winget install Apache.Maven` not found | Package not in the winget catalog | Downloaded the Maven binary zip and extracted it to `C:\\tools`. |

| `docker build` could not find `Dockerfile` | Notepad saved `Dockerfile.txt` | Renamed the file to `Dockerfile`. |

| `kubectl --version` error | kubectl uses `version --client` | Used `kubectl version --client`. |



\## Security notes



\- The AWS access key was not committed to Git. Credentials stay in the local AWS CLI profile.

\- The container runs as a non-root user (`app`).

\- `.gitignore` excludes build output, Terraform state, `.tfvars`, and key files.



\## Next phase



Phase 2: Terraform for the VPC, EKS cluster, ECR repository, and the EC2 instance for Jenkins and SonarQube.

