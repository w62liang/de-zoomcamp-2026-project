# GitHub Data Engineering: What Are Programmers Doing

## Project Overview
This project implements an end-to-end data engineering pipeline to monitor and analyze real-time developer/programmer activities on GitHub. After collecting streaming data with information on various kinds of Github live events such as repository stars, pushes, and pull requests, we realized reliable visualization of event type distribution and most popular programming languages during the latest one hour.

![alt text](dashboard.png)

---

## 1. Technology Stack

| Category | Technology | Purpose |
| :--- | :--- | :--- |
| **Cloud Infrastructure** | **Google Cloud Platform (GCP)** | Infrastructure hosting and scalable compute resources (GCE). |
| **Containerization** | **Docker & Docker Compose** | Environment isolation and microservice management. |
| **Orchestration** | **Kestra** | Workflow scheduling, dependency management, and task execution. |
| **Message Broker** | **Redpanda (Kafka)** | Real-time message queuing and asynchronous data decoupling. |
| **Processing** | **Python (Pandas)** | Data cleaning, NaN sanitization, and categorical aggregation. |
| **Visualization** | **Streamlit & Plotly** | Professional web-based interactive analytical dashboard. |

---

## 2. Data Source and API
The pipeline consumes real-time data from the **GitHub REST API** (Events endpoint).

* **Source URL**: `https://api.github.com/events`
* **Data Format**: JSON
* **Authentication**: GitHub Personal Access Token (PAT) for optimized rate limit management.
* **Key Metrics Extracted**:
  * `type`: Specific event identifiers (e.g., WatchEvent, PushEvent, CreateEvent).
  * `actor`: Metadata regarding the developer initiating the action.
  * `repo`: Target repository information and associated metadata.
  * `language`: Primary programming language (extracted and cleaned for analysis).

---

## 3. System Architecture

The pipeline follows a **Collector-Viewer Architecture** to ensure high availability and data integrity:

1. **Ingestion Layer**: Kestra orchestrates Python tasks that fetch raw events from the GitHub API and publish them to a Redpanda topic.
2. **Buffering Layer**: Redpanda serves as a high-performance message broker, decoupling ingestion from downstream consumption.
3. **Persistence Layer**: A dedicated Python Collector script consumes the stream from Redpanda, performing "Shadow Copy" operations to a local CSV for persistent storage, avoiding file-lock conflicts in Windows environments.
4. **Presentation Layer**: Streamlit reads the persistent dataset, performs final statistical aggregations, and renders professional-grade interactive charts via Plotly.

---

## 4. Data Analysis and Visualization

The analytical dashboard focuses on two primary categorical distributions:

### Developer Behavior Analysis
An interactive **Pie Chart** visualizes the distribution of event types. This allows for an empirical assessment of whether current activity is driven by content consumption (e.g., WatchEvent/Starring) or active code contribution (e.g., PushEvent).
* **Feature**: Includes a dynamic legend and percentage labels for precise comparative analysis.

### Technology Trend Analysis
A **Ranked Bar Chart** displays the most prevalent programming languages within the event stream. 
* **Sorting Logic**: Data is sorted in descending order of frequency to highlight dominant technologies.
* **Cleaning Protocol**: Non-informative values (e.g., `NaN`, `Unknown`, `None`) are sanitized to ensure the validity of the statistical distribution.

---

## 5. Setups

### Prerequisites
* Docker and Docker Compose
* Python 3.10+
* Google Cloud Platform account (GCE enabled)
* GitHub Personal Access Token

### Execution Steps
1. **Initialize Infrastructure**:
   ```bash
   docker-compose up -d
    ```
2. **Execute Data Harvesting**:
Run the collector to pull historical/streamed data from Redpanda into the local persistence layer.
    ```bash
    python ingestion/dump_data.py
    ```
3. **Launch Analytics Dashboard**:
    ```bash
    python -m streamlit run ingestion/app_local.py --server.port 8888
    ```
---

## 6. Future Extensions
* **Data Warehousing**: Transitioning the storage layer from flat-file CSV to Google BigQuery for enterprise-scale queries.
* **Schema Evolution**: Implementing dbt (data build tool) for SQL-based transformation, data quality testing, and lineage tracking once a data warehouse is integrated.
* **Stream Processing**: Integrating Apache Flink for complex windowed aggregations directly on the Redpanda stream.

---

