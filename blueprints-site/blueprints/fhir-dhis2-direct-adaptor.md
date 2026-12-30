---
id: BP-05
title: Direct FHIR-to-DHIS2 Sync via 3P FHIR Adaptors
status: concept
order: 2
featured: false
question: >
  When should a deployment connect a FHIR server directly to DHIS2 through a 3P
  FHIR adaptor versus aggregating via FHIR Data Pipes and OpenFn?
summary: >
  Compares direct resource-to-DHIS2 Tracker adaptors against the field-proven
  SQL warehouse mediator pattern (BP-01) so architects can pick the right fit.
category: Hybrid & Coexistence
systems:
  - HL7 FHIR R4
  - 3P FHIR Adaptors
  - DHIS2
  - OHS FHIR Info Gateway
origin: "OHS Hybrid Architecture · DHIS2 Coexistence Trade-offs"
cover:
  from: "#5A44C4"
  to: "#5F6368"
  image: "assets/covers/fhir-dhis2-direct-adaptor.svg"
diagram:
  image: "assets/diagrams/fhir-dhis2-direct-adaptor-arch.svg"
  caption: "Side-by-side comparison of direct 3P FHIR-to-DHIS2 adaptors (Track A) versus SQL warehouse mediation with Data Pipes + OpenFn (Track B / BP-01)."
kpis:
  - { value: "Case-level", label: "Target fit for individual DHIS2 Tracker events and longitudinal case notifications" }
  - { value: "Decision guide", label: "Clarifies when to choose direct adaptors vs. BP-01 Data Pipes + OpenFn" }
  - { value: "Concept", label: "Seeking field benchmarks and open reference adaptor configurations" }
links:
  - { label: Compare with BP-01 (Field-proven), url: "#/fhir-to-dhis2-openfn", primary: true }
  - { label: OHS Adoption Pathways, url: "https://docs.ohs.foundation/overview/solutions-and-pathways/" }
---

{{kpis}}

## The question | Direct event sync vs. warehouse-mediated aggregation

Teams connecting a FHIR R4 server to DHIS2 generally face a fork in the road: deploy a **3P FHIR-to-DHIS2 adaptor** (or mediator) that maps FHIR resources directly into DHIS2 APIs, or route FHIR data through **FHIR Data Pipes** into a SQL warehouse and push aggregates with **OpenFn** (see [BP-01](#/fhir-to-dhis2-openfn)).

## Architecture | Comparing both tracks

{{diagram}}

## Decision matrix | Choosing between Track A and Track B

| Criterion | Track A: Direct 3P FHIR Adaptor (This concept) | Track B: Data Pipes + SQL + OpenFn (BP-01 Field-proven) |
| --- | --- | --- |
| **Primary DHIS2 target** | DHIS2 Tracker / individual case events (`/api/tracker`) | DHIS2 Aggregate `dataValueSets` (monthly/weekly HMIS) |
| **Transformation model** | Event-driven resource mapping (Subscription / webhook) | Batch SQL-on-FHIR ViewDefinitions + SQL aggregation |
| **Cross-visit denominators** | Hard inside stateless per-resource mappers | Natural in SQL (`COUNT DISTINCT`, cohort windows) |
| **Infrastructure footprint** | Adaptor / mediator service between FHIR & DHIS2 | Requires FHIR Data Pipes + SQL warehouse + OpenFn |

## Caveats & failure modes | What to watch for in direct adaptors

- **ID & OrgUnit reconciliation**: Every incoming `Patient`, `Location`, and coded `Observation` must map cleanly to DHIS2 Tracked Entity Instance (TEI) UIDs, OrgUnits, and OptionSets—otherwise DHIS2 rejects imports silently or creates duplicate TEIs.
- **Metadata drift**: Changes to DHIS2 program stages or mandatory attributes require coordinated updates to the adaptor mapping spec.
- **Auditability**: Unlike a SQL warehouse where M&E teams can inspect intermediate tables, direct adaptors require strong dead-letter queues and payload logging for troubleshooting failed syncs.

## Get involved | Contribute a field benchmark

If you are running a direct FHIR-to-DHIS2 adaptor alongside OHS components (for example for disease surveillance or DHIS2 Tracker case notification), share your mapping profile and operational lessons to advance this concept to a reference architecture.
