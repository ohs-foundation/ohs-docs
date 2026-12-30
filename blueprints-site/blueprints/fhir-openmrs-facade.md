---
id: BP-03
title: Hybrid FHIR + OpenMRS Integration via FHIR Facade
status: pilot
order: 1
featured: false
question: >
  How can offline-first FHIR mobile apps and SQL-on-FHIR analytics coexist with
  an existing OpenMRS EHR without replacing its core database?
summary: >
  Route OHS mobile clients through the OHS FHIR Info Gateway to the OpenMRS
  FHIR2 R4 facade, while running FHIR Data Pipes against the same FHIR endpoint
  for unified SQL analytics.
category: Hybrid & Coexistence
systems:
  - OHS Mobile / KMP FHIR SDK
  - OHS FHIR Info Gateway
  - OpenMRS
  - OpenMRS FHIR2 Module
  - OHS FHIR Data Pipes
origin: "OHS Hybrid Architecture · Coexistence with Global Goods"
implementers:
  - ICRC
  - Madiro
  - OpenMRS
implementers_status: "To be confirmed"
deployment_context: "Believed to be developed and piloted by ICRC, Madiro, and OpenMRS (to be confirmed)"
cover:
  from: "#2D86C4"
  to: "#5A44C4"
  image: "assets/covers/fhir-openmrs-facade.svg"
diagram:
  image: "assets/diagrams/fhir-openmrs-facade-arch.svg"
  caption: "OHS mobile apps sync through Info Gateway to the OpenMRS FHIR2 R4 facade, while FHIR Data Pipes exports relational tables for analytics."
kpis:
  - { value: "FHIR2 R4", label: "Standard REST facade (/openmrs/ws/fhir2/R4) without changing core OpenMRS tables" }
  - { value: "Two-way sync", label: "Supports offline-first mobile capture alongside existing hospital EHR workflows" }
  - { value: "In pilot (TBC)", label: "Believed to be developed and piloted by ICRC, Madiro, and OpenMRS (to be confirmed)" }
links:
  - { label: OpenMRS Test Server Tutorial, url: "https://docs.ohs.foundation/tutorials-and-codelabs/data-pipes-test-servers/", primary: true }
  - { label: OHS Adoption Pathways, url: "https://docs.ohs.foundation/overview/solutions-and-pathways/" }
  - { label: OpenMRS FHIR2 Module, url: "https://wiki.openmrs.org/display/projects/FHIR+Module" }
---

{{kpis}}

## The question | Extending OpenMRS without replacing the hospital EHR

Many national and hospital deployments already run **OpenMRS** as their facility-level electronic medical record (EMR), backed by MySQL and localized clinical concept dictionaries. Teams want to deploy offline-capable community health apps built with Open Health Stack SDKs—and run modern SQL-on-FHIR indicator pipelines—without ripping out OpenMRS or duplicating patient records in an unlinked database.

## Architecture | Info Gateway + OpenMRS FHIR2 Facade + Data Pipes

{{diagram}}

1. **Standard FHIR facade on OpenMRS**: The OpenMRS **FHIR2 module** exposes an HL7 FHIR R4 REST API (`/openmrs/ws/fhir2/R4`) directly over the OpenMRS domain model and MySQL database.
2. **Scoped frontline sync**: Mobile clients built with the Kotlin Multiplatform / Android FHIR SDK sync through the **OHS FHIR Info Gateway**, which enforces SMART-on-FHIR / OIDC access rules and patient-list boundaries before forwarding requests to the OpenMRS FHIR2 endpoint.
3. **Analytics without touching OpenMRS SQL**: **FHIR Data Pipes** reads standardized FHIR resources from the FHIR2 facade (or a mirrored FHIR cache) and materializes flat SQL-on-FHIR tables for Superset dashboards and data science notebooks.

## Design considerations | Practical integration checkpoints

- **Resource & search parameter coverage**: Verify which FHIR R4 search parameters (`_lastUpdated`, `_include`, patient compartment filters) the deployed version of the OpenMRS FHIR2 module supports before finalizing mobile sync queries.
- **Concept dictionary alignment**: OpenMRS relies heavily on CIEL / site-specific concept IDs inside Observations and Encounters. Publish clear Questionnaire-to-concept code mappings so mobile forms map cleanly to OpenMRS concepts.
- **Read load isolation**: Schedule FHIR Data Pipes batch extraction during off-peak facility hours—or extract from a read replica / dedicated FHIR mirror—so analytical queries never contend with clinic point-of-care workflows.

## Pilot status (TBC) | ICRC, Madiro, and OpenMRS

This architecture reflects the documented OpenMRS coexistence pattern in OHS docs and is verifiable locally with the OpenMRS Docker Compose test server. It is understood to have been developed by **ICRC**, **Madiro**, and **OpenMRS** and is currently being piloted—though the exact deployment scope and production status are **to be confirmed**.

If you are involved in this pilot or have shipped OHS + OpenMRS FHIR2 in live clinics, open an issue or pull request to confirm the partner tags and share deployment metrics.
