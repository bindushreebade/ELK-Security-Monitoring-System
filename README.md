# Centralized Security Log Monitoring with ELK Stack

A Docker-based proof of concept for centralized Linux SSH authentication log monitoring using the **Elastic Stack (Elasticsearch, Logstash, and Kibana)**.

The project ingests synthetic SSH authentication logs from multiple simulated Linux servers, parses and structures the events using Logstash, stores them in Elasticsearch, and provides security dashboards and brute-force detection through Kibana.

## 1. Project Objectives

- Centralize SSH authentication logs from multiple simulated servers.
- Parse raw log messages into structured security events.
- Identify successful and failed login attempts.
- Visualize authentication activity and suspicious source IP addresses.
- Configure threshold-based alerts to detect potential SSH brute-force activity.
- Demonstrate a scalable architecture for centralized security monitoring.

## 2. Technology Stack

| Component | Technology | Purpose |
|---|---|---|
| Log collection and processing | Logstash 9.6.0 | Reads, parses, and transforms authentication logs |
| Log storage and search | Elasticsearch 9.6.0 | Indexes and stores structured events |
| Visualization and alerting | Kibana 9.6.0 | Dashboards, data exploration, and alert rules |
| Containerization | Docker Compose | Runs and manages the ELK services |
| Log generation | Python | Generates synthetic SSH authentication events |
| Query language | Kibana Query Language (KQL) | Filters and investigates security events |

## 3. Project Structure

```text
ELK-Security-Monitoring/
│
├── docker-compose.yml
├── README.md
│
├── architecture/
│   ├── architecture.md
│   └── mermaid-diagram.png
│
├── logs/
│   └── auth.log
│
├── logstash/
│   └── pipeline/
│       └── logstash.conf
│
└── scripts/
    └── generate_logs.py
```

## 4. System Setup and Execution

### Prerequisites

- Windows 11
- Docker Desktop installed and running
- Python installed
- PowerShell or a compatible terminal

### Start the ELK Stack

From the project directory, execute:

```powershell
docker compose up -d
```

Verify the running services:

```powershell
docker compose ps
```

The deployment consists of three services:

- Elasticsearch: `http://localhost:9200`
- Kibana: `http://localhost:5601`
- Logstash monitoring API: `http://localhost:9600`

### Generate Synthetic Authentication Logs

Run the Python log generator:

```powershell
python scripts/generate_logs.py
```

The script generates simulated SSH authentication events, including successful logins, failed password attempts, different usernames, source IP addresses, and multiple hostnames.

Restart Logstash to read the regenerated log file from the beginning:

```powershell
docker compose restart logstash
```

**Note:** The current demo configuration reads the file again when Logstash restarts. This can result in duplicate Elasticsearch documents. For production deployments, persistent file tracking and appropriate ingestion controls should be configured.

## 5. Log Processing Pipeline

Logstash processes the authentication logs through the following stages:

1. **Input:** Reads the SSH authentication log file.
2. **Preprocessing:** Removes Windows carriage-return characters where necessary.
3. **Parsing:** Uses Grok patterns to extract information from successful and failed SSH login messages.
4. **Timestamp normalization:** Converts extracted timestamps into Elasticsearch-compatible event timestamps.
5. **Field transformation:** Structures the extracted information into searchable fields.
6. **Classification:** Identifies authentication event outcomes as success or failure.
7. **Indexing:** Sends processed events to Elasticsearch under the `auth-logs` index.

### Structured Event Fields

| Field | Description |
|---|---|
| `@timestamp` | Authentication event timestamp |
| `host.name` | Host generating the event |
| `user.name` | Username involved in the login |
| `source.ip` | Source IP address |
| `source.port` | Source port |
| `process.pid` | SSH process ID |
| `event.category` | Event classification |
| `event.type` | Type of event |
| `event.action` | Authentication action |
| `event.outcome` | Success or failure |

## 6. Verify Log Ingestion

Check whether Elasticsearch has indexed the authentication events:

```powershell
Invoke-RestMethod "http://localhost:9200/auth-logs/_count"
```

A non-zero document count confirms that events have been indexed.

You can also inspect the index using:

```powershell
Invoke-RestMethod "http://localhost:9200/_cat/indices?v"
```

## 7. Kibana Configuration

### Create a Data View

In Kibana:

1. Open Stack Management.
2. Navigate to Data Views.
3. Create a data view named `Authentication Logs`.
4. Set the index pattern to `auth-logs`.
5. Select `@timestamp` as the timestamp field.

Use Discover to inspect individual authentication events and verify the parsed fields.

### Useful KQL Queries

**Failed authentication attempts**

```text
event.outcome: "failure"
```

**Successful authentication attempts**

```text
event.outcome: "success"
```

**Failed attempts from a particular IP**

```text
event.outcome: "failure" and source.ip: "203.0.113.77"
```

**Failed attempts involving invalid users**

```text
event.outcome: "failure" and user.name: "oracle"
```

## 8. Security Monitoring Dashboard

The Kibana dashboard, `SSH Security Monitoring Dashboard`, provides an overview of authentication activity through the following panels:

1. **Total Login Attempts:** Displays the total number of indexed authentication events.
2. **Failed Login Attempts:** Shows unsuccessful authentication attempts.
3. **Successful Login Attempts:** Displays successful authentication activity.
4. **Top 10 Source IP Addresses:** Identifies IP addresses generating the highest number of login events.
5. **Top 10 Targeted Usernames:** Highlights usernames frequently involved in authentication attempts.
6. **Login Activity Over Time:** Displays login trends and distinguishes successful from failed attempts.

An additional information panel documents the configured SSH brute-force detection rule.

## 9. SSH Brute-Force Detection and Alerting

A Kibana Index Threshold alert rule is configured to identify repeated failed authentication attempts.

### Rule Configuration

| Parameter | Configuration |
|---|---|
| Rule name | SSH Brute Force Detection |
| Rule type | Index Threshold |
| Monitored index | `auth-logs` |
| Aggregation | Count of documents |
| Filter | `event.outcome: "failure"` |
| Grouping | Top 10 `source.ip.keyword` values |
| Threshold | Above 4 |
| Evaluation window | Last 5 minutes |

### Detection Logic

The rule evaluates failed authentication events over a five-minute window and groups them by source IP address.

When an individual IP address generates five or more failed login attempts within the evaluation window, the threshold condition is met and Kibana generates an alert.

### Testing

Synthetic failed-login events are appended to the authentication log using test source IP addresses.

The resulting events are processed by Logstash and indexed in Elasticsearch. The alert rule evaluates the events to test whether the configured threshold is met.

Alert instances can be inspected in Kibana's alerting interface.

**Note:** The configured rule provides Kibana-based alert detection. External email or messaging notifications require an appropriate action connector and notification configuration.

## 10. Architecture

The following diagram illustrates the proposed centralized, multi-cluster security monitoring architecture.

![ELK Security Monitoring Architecture](architecture/mermaid-diagram.png)

The proposed architecture separates application infrastructure, infrastructure-level log sources, and centralized monitoring components.

The current implementation is a local, single-node Elasticsearch deployment using Docker Compose. The multi-cluster architecture is a proposed production design and is not deployed as part of this proof of concept.

## 11. Security and Deployment Considerations

This project is intended for isolated local demonstration and learning purposes.

- Elasticsearch security is disabled in the current local configuration.
- Elasticsearch and Kibana are exposed only on localhost.
- Authentication events are synthetic and do not represent actual production activity.
- The configured alert encryption key is intended only for local demonstration.
- Production deployment would require authentication, TLS encryption, secure credential management, access controls, persistent storage, and appropriate monitoring infrastructure.
- Production log collection would typically use agents such as Filebeat or Elastic Agent across the monitored hosts.

## 12. Conclusion

This project demonstrates an end-to-end security log monitoring workflow using the ELK Stack.

It covers log generation, centralized ingestion, parsing, indexing, visualization, and threshold-based detection of suspicious SSH authentication activity.

The implementation provides a foundation for understanding centralized security monitoring and demonstrates how a proposed multi-cluster architecture could support a larger production environment.