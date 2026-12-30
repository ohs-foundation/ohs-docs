---
id: BP-01
title: Hybrid FHIR to DHIS2 reporting via OpenFn
status: field-proven
order: 1
featured: true
question: >
  How do we connect frontline FHIR-native patient care with national DHIS2
  aggregate reporting without double data entry?
summary: >
  FHIR Data Pipes flattens clinical FHIR R4 resources into SQL indicator tables,
  and OpenFn runs scheduled transformation jobs to push verified aggregate
  payloads into DHIS2.
category: Hybrid & Coexistence
systems:
  - OHS FHIR Data Pipes
  - SQL Data Warehouse
  - OpenFn
  - DHIS2
  - HL7 FHIR R4
implementers:
  - Nawi
  - Palladium
  - OpenFn
project: Data.FI
deployment_context: "National HMIS aggregate reporting pipeline from clinical FHIR stores"
origin: "Data.FI field deployment · OHS Hybrid Architecture"
cover:
  from: "#07858A"
  to: "#2D86C4"
  image: "assets/covers/fhir-to-dhis2-openfn.svg"
diagram:
  image: "assets/diagrams/fhir-to-dhis2-openfn-arch.svg"
  caption: "Clinical FHIR resources flow through FHIR Data Pipes into a SQL warehouse before OpenFn submits aggregate indicator payloads to DHIS2."
video:
  url: "https://www.loom.com/share/3cbdb4e7c1a5441dbb0ca743d7c5392a?sid=022bef88-b9de-4f5f-849f-4fea7efaa742"
  title: "Walkthrough: Data Integration Workflow with FHIR Data Pipes and OpenFn"
  caption: "Demonstrates pushing clinical FHIR resources through FHIR Data Pipes into an SQL data warehouse and automating indicator submission into DHIS2 with OpenFn."
kpis:
  - { value: "Field-proven", label: "Implemented by Nawi and Palladium with OpenFn under the Data.FI project" }
  - { value: "SQL-on-FHIR", label: "Flattens nested clinical FHIR resources into relational indicator tables first" }
  - { value: "Zero double entry", label: "Automates monthly aggregate reporting from patient-level care records to DHIS2" }
links:
  - { label: Watch Loom walkthrough, url: "https://www.loom.com/share/3cbdb4e7c1a5441dbb0ca743d7c5392a?sid=022bef88-b9de-4f5f-849f-4fea7efaa742", primary: true }
  - { label: OHS Adoption Pathways, url: "https://docs.ohs.foundation/overview/solutions-and-pathways/" }
  - { label: FHIR Data Pipes on GitHub, url: "https://github.com/ohs-foundation/fhir-data-pipes" }
  - { label: OpenFn Platform, url: "https://www.openfn.org/" }
---

{{kpis}}

## The question | Bridging patient-level care and national aggregate reporting

Ministries of health and implementing partners increasingly capture longitudinal, patient-centered care in HL7 FHIR—often using offline-first mobile apps—while national health management information systems (HMIS) rely on **DHIS2** for monthly aggregate reporting.

Asking clinic teams to enter patient visits into a mobile EMR and then re-tally monthly figures into DHIS2 introduces reporting delays, transcription errors, and staff burden. At the same time, pushing raw nested FHIR JSON bundles directly into DHIS2 aggregate endpoints makes denominator logic and auditability brittle.

## Architecture | FHIR Data Pipes + SQL warehouse + OpenFn

{{diagram}}

1. **Clinical capture & storage**: Frontline care applications synchronize FHIR R4 resources (Patients, Encounters, Observations, Immunizations) through the OHS FHIR Info Gateway into a standard FHIR server.
2. **Flattening via FHIR Data Pipes**: OHS FHIR Data Pipes executes declarative **SQL-on-FHIR** ViewDefinitions in batch or streaming mode, producing clean relational tables in a SQL data warehouse (such as PostgreSQL).
3. **Dual-purpose warehouse**: Population health dashboards (such as Apache Superset) and data science notebooks query those SQL tables directly, without loading the transactional FHIR server.
4. **Automated DHIS2 submission via OpenFn**: OpenFn triggers scheduled workflow jobs against the SQL warehouse indicators, maps clinic codes and data elements to DHIS2 metadata, and posts `dataValueSets` into DHIS2.

## Pattern comparison | Why mediate via a SQL warehouse before OpenFn?

| Approach | Mechanism | Strengths | Trade-offs |
| --- | --- | --- | --- |
| **Data Pipes + SQL + OpenFn (This blueprint)** | Flatten FHIR to SQL views first, then run OpenFn jobs to DHIS2 | Auditable SQL indicator logic; powers BI dashboards from the same tables; resilient retry and scheduling in OpenFn | Adds a warehouse hop; best suited for aggregate and periodic reporting rather than sub-second Tracker sync |
| **Direct 3P FHIR-to-DHIS2 adaptor** | Mediator translates incoming FHIR Bundles straight to DHIS2 Tracker/Events | Useful for individual-level event mirroring without a warehouse | Harder to express cohort denominators across longitudinal visits (see BP-05) |
| **Manual tally & DHIS2 entry** | Clinicians re-enter summary counts at month end | Zero integration engineering | High staff burden, lag, and reconciliation drift |

## Field implementation | Data.FI deployment by Nawi and Palladium

This pattern has been implemented in the field by **Nawi** and **Palladium** using **OpenFn** as part of the **Data.FI** project:

- **Shared SQL contract**: Separating FHIR extraction (`fhir-data-pipes`) from DHIS2 API orchestration (`OpenFn`) lets clinical informaticists own SQL-on-FHIR indicator definitions while integration engineers manage DHIS2 org-unit mappings, credentials, and retry queues in OpenFn.
- **Observable runs**: Each OpenFn run logs the exact SQL query window and DHIS2 import summary, giving country M&E teams clear reconciliation trails between patient records and national HMIS totals.

## Trade-offs & caveats | Real-world constraints to plan for

- **Not a silver bullet for legacy data quality**: Standardizing pipelines in FHIR and SQL surfaces missing codes, duplicate facilities, or incomplete clinical fields—teams still need data-quality governance at the point of care.
- **Org-unit & metadata drift**: DHIS2 data element IDs, category option combos, and org-unit hierarchies change over time; maintain versioned mapping tables in OpenFn or the SQL warehouse.
- **Incremental watermarks**: Configure idempotent time-window queries in OpenFn so retries never double-count encounters in DHIS2.
