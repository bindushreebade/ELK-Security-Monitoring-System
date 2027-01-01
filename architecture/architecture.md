# Proposed multi-cluster architecture

The local proof of concept runs one Elasticsearch single-node cluster to keep the assignment reproducible on a laptop. The target architecture below separates ingestion domains and central monitoring.

```mermaid
flowchart TB
  subgraph Sources["Distributed log sources"]
    L1["Linux servers"]
    L2["Application servers"]
    L3["Identity / authentication services"]
    U["Users / operations teams"]
  end
  subgraph Collect["Collection and processing"]
    B1["Elastic Agent / Filebeat"]
    LS1["Logstash pipeline A"]
    LS2["Logstash pipeline B"]
  end
  subgraph Domains["Independent Elasticsearch clusters"]
    C1["Cluster A - Infrastructure"]
    C2["Cluster B - Applications"]
  end
  subgraph Central["Central security monitoring"]
    CCS["Central monitoring cluster"]
    KB["Kibana"]
    AL["Alerting rules"]
  end
  L1 --> B1
  L2 --> B1
  L3 --> B1
  B1 --> LS1
  B1 --> LS2
  LS1 --> C1
  LS2 --> C2
  C1 --> CCS
  C2 --> CCS
  CCS --> KB
  CCS --> AL
  U --> KB
```

## Design notes
- Agents collect logs close to their source; Logstash normalizes and enriches events.
- Separate clusters provide workload and failure-domain isolation.
- A central monitoring cluster can use cross-cluster search (CCS) to query remote clusters, or receive selected normalized security events through a forwarding pipeline.
- Kibana users should be authenticated and assigned role-based access to only the spaces and data they need.
- This diagram is a proposed production topology, not a claim that multiple Elasticsearch clusters are deployed in the local demo.
