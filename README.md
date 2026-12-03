# Jenkins Multibranch Pipeline — All 4 Environments (`dev`, `qa`, `staging`, `main`)

One shared `README.md` covers all four branches and target environments so every team member has a single reference for how each environment is configured, validated, and run.

---

## 1. Quick Matrix Across All 4 Environments

| Git Branch | Target Env | `log_level` | `replicas` | Disallowed Log Levels | Manual Approval | Report Artifact |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `dev` | `dev` | `DEBUG` | `1` | None | No | `report-dev-<build>.json` |
| `qa` | `qa` | `INFO` | `2` | `DEBUG` | No | `report-qa-<build>.json` |
| `staging` | `staging` | `INFO` | `3` | `DEBUG` | No | `report-staging-<build>.json` |
| `main` | `prod` | `WARN` | `4` | `DEBUG`, `INFO` | Yes (`input`) | `report-main-<build>.json` |

---

## 2. Repository Structure

```text
.
├── Jenkinsfile              # Branch-specific pipeline entrypoint
├── README.md                # Shared reference guide for all 4 environments
├── config/
│   └── env.json             # Branch-specific environment config
├── app/
│   └── service.py           # Builds and prints branch + environment status payload
├── tests/
│   └── test_service.py      # Unit tests
└── scripts/
    └── pipeline_runner.py   # Shared validation, test runner, and report generator
```

---

## 3. Environment-by-Environment Reference

### A. `dev` Branch -> `dev` Environment
- **Purpose:** Fast developer feedback with debug logging and 1 replica.
- **`config/env.json`:**
  ```json
  {
    "service_name": "billing-api",
    "environment": "dev",
    "log_level": "DEBUG",
    "replicas": 1
  }
  ```
- **`Jenkinsfile` command:**
  ```groovy
  sh "python3 scripts/pipeline_runner.py '${BRANCH_NAME}' 'dev' '${BUILD_NUMBER}' '1' ''"
  ```
- **Local run:**
  ```bash
  BRANCH_NAME=dev BUILD_NUMBER=1 python3 scripts/pipeline_runner.py dev dev 1 1 ""
  ```

### B. `qa` Branch -> `qa` Environment
- **Purpose:** QA verification with at least 2 replicas and no `DEBUG` logs.
- **`config/env.json`:**
  ```json
  {
    "service_name": "billing-api",
    "environment": "qa",
    "log_level": "INFO",
    "replicas": 2
  }
  ```
- **`Jenkinsfile` command:**
  ```groovy
  sh "python3 scripts/pipeline_runner.py '${BRANCH_NAME}' 'qa' '${BUILD_NUMBER}' '2' 'DEBUG'"
  ```
- **Local run:**
  ```bash
  BRANCH_NAME=qa BUILD_NUMBER=1 python3 scripts/pipeline_runner.py qa qa 1 2 "DEBUG"
  ```

### C. `staging` Branch -> `staging` Environment
- **Purpose:** Pre-release staging check with at least 3 replicas and no `DEBUG` logs.
- **`config/env.json`:**
  ```json
  {
    "service_name": "billing-api",
    "environment": "staging",
    "log_level": "INFO",
    "replicas": 3
  }
  ```
- **`Jenkinsfile` command:**
  ```groovy
  sh "python3 scripts/pipeline_runner.py '${BRANCH_NAME}' 'staging' '${BUILD_NUMBER}' '3' 'DEBUG'"
  ```
- **Local run:**
  ```bash
  BRANCH_NAME=staging BUILD_NUMBER=1 python3 scripts/pipeline_runner.py staging staging 1 3 "DEBUG"
  ```

### D. `main` Branch -> `prod` Environment
- **Purpose:** Production rollout with at least 4 replicas, `WARN`/`ERROR` logging only, and manual approval before archiving/deploying.
- **`config/env.json`:**
  ```json
  {
    "service_name": "billing-api",
    "environment": "prod",
    "log_level": "WARN",
    "replicas": 4
  }
  ```
- **`Jenkinsfile` validation command:**
  ```groovy
  sh "python3 scripts/pipeline_runner.py '${BRANCH_NAME}' 'prod' '${BUILD_NUMBER}' '4' 'DEBUG,INFO'"
  ```
- **Local run:**
  ```bash
  BRANCH_NAME=main BUILD_NUMBER=1 python3 scripts/pipeline_runner.py main prod 1 4 "DEBUG,INFO"
  ```

---

## 4. Expected Output Format (All Environments)

Every run prints the branch, target environment, build number, and JSON payload:

```text
=== START | BRANCH: staging | ENV: staging | BUILD: #6 ===
..
----------------------------------------------------------------------
Ran 2 tests in 0.002s

OK
[DEPLOY SIM] BRANCH: staging -> ENV: staging | REPLICAS: 3
{
  "timestamp_utc": "2026-12-02T06:14:00.000000+00:00",
  "branch": "staging",
  "environment": "staging",
  "build_number": "6",
  "service": "billing-api",
  "log_level": "INFO",
  "replicas": 3,
  "url": "[https://staging.example.internal/billing-api](https://staging.example.internal/billing-api)"
}
=== DONE  | BRANCH: staging | ENV: staging | REPORT: report-staging-6.json ===
```

---

## 5. Jenkins Multibranch Setup Checklist

1. Create a **Multibranch Pipeline** job in Jenkins.
2. Add the **Git** repository source and set branch discovery filter to `dev|qa|staging|main` (optional).
3. Set **Build Configuration** to `by Jenkinsfile` with script path `Jenkinsfile`.
4. Save and run **Scan Multibranch Pipeline Now**.
5. Open each branch job (`dev`, `qa`, `staging`, `main`) to check console output and archived JSON reports.

---

## 6. Plugins for Easier Viewing (Optional)

Core **Pipeline** and **Git / Branch API** plugins are enough to run builds, read **Console Output**, and download **Build Artifacts**. For easier visual inspection in the Jenkins UI:

- **Pipeline Graph View (`pipeline-graph-view`):** Adds an interactive stage graph and direct stage log navigation inside standard Jenkins (modern replacement for deprecated **Blue Ocean**).
- **Pipeline: Stage View (`pipeline-stage-view`):** Shows stage-by-stage timing and status columns per build.
- **No per-branch setup needed:** Once **Pipeline Graph View** is installed, it works automatically across all branch builds with no `Jenkinsfile` changes.
- **Where to look:** Open any branch build (`dev`, `qa`, `staging`, or `main`) and click **Pipeline Overview** in the left menu.
- **Optional UI toggles:** To show graphs directly on job or build pages, go to **Manage Jenkins** -> **Appearance** and enable the graph display options.
- **Why this one:** **Pipeline Graph View** is actively maintained and replaces deprecated **Blue Ocean** for clean visual stage inspection.

To install: **Manage Jenkins** -> **Plugins** -> **Available plugins** -> search the plugin name -> **Install**.