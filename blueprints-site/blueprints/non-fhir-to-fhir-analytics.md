---
id: BP-04
title: Harmonizing Non-FHIR Collectors into FHIR Analytics
status: field-proven
order: 2
featured: false
question: >
  How can health programs running legacy non-FHIR data collectors adopt
  standardized SQL-on-FHIR analytics incrementally before rebuilding frontline apps?
summary: >
  Transform data from legacy field tools into FHIR R4 resources using OpenFn or
  OpenHIM, then use OHS FHIR Data Pipes to feed unified population dashboards.
category: Hybrid & Coexistence
systems:
  - Non-FHIR Field Collectors
  - OpenFn
  - OpenHIM
  - HL7 FHIR R4
  - OHS FHIR Data Pipes
origin: "OHS Hybrid Architecture · Incremental Modernization"
implementers:
  - SUMMIT Institute for Development
  - OpenFn
deployment_context: "Implemented by multiple teams, including SUMMIT Institute for Development (non-FHIR to FHIR via OpenFn)"
cover:
  from: "#D97706"
  to: "#2D86C4"
  image: "assets/covers/non-fhir-to-fhir-analytics.svg"
diagram:
  image: "assets/diagrams/non-fhir-to-fhir-analytics-arch.svg"
  caption: "Non-FHIR collectors are mapped into FHIR R4 via OpenFn or OpenHIM, joining FHIR-native apps inside one SQL-on-FHIR warehouse."
kpis:
  - { value: "Incremental", label: "Standardize backend analytics first while field teams keep existing tools" }
  - { value: "Unified SQL", label: "Combine legacy program data and new FHIR-native apps in one ViewDefinition schema" }
  - { value: "Field-proven", label: "Implemented by multiple programs including SUMMIT Institute for Development via OpenFn" }
links:
  - { label: Architecture Samples (Sample 5), url: "https://docs.ohs.foundation/overview/architecture-samples/#sample-5-for-hybrid-architectures-and-non-fhir-coexistence", primary: true }
  - { label: SUMMIT Institute for Development, url: "https://www.sid-indonesia.org" }
  - { label: OpenFn Platform, url: "https://www.openfn.org/" }
  - { label: FHIR Data Pipes, url: "https://github.com/ohs-foundation/fhir-data-pipes" }
---

{{kpis}}

## The question | Transitioning from program silos without a big-bang rewrite

Most digital health ecosystems start with custom or non-FHIR data collection apps tied to vertical disease programs. Rebuilding every frontline application at once is rarely realistic—yet ministries and partners still need cross-program, patient-centric analytics and a gradual path toward FHIR standards.

## Architecture | 3P Harmonization into a Shared FHIR Store

{{diagram}}

1. **Keep existing collectors running**: Frontline workers continue using deployed non-FHIR mobile or web tools writing to their existing database.
2. **Harmonize to FHIR via 3P mapping tools**: Integration platforms such as **OpenFn**, **OpenHIM**, or custom ETL jobs map incoming records into standard FHIR R4 `Patient`, `Encounter`, and `Observation` resources.
3. **Coexist with new FHIR-native apps**: New mobile workflows built on OHS SDKs sync straight to the same central FHIR server through the OHS FHIR Info Gateway.
4. **Single analytics pipeline**: **FHIR Data Pipes** flattens both legacy-derived and FHIR-native records using shared SQL-on-FHIR ViewDefinitions, powering unified dashboards and notebooks.

## Reality check & caveats | Honest limits of hybrid harmonization

- **Won't automatically fix legacy data quality**: Moving records into FHIR promotes consistent structure and richer longitudinal analysis, but missing identifiers, free-text fields, or unstandardized codes in source tools still require cleaning rules during mapping.
- **Deterministic identifiers**: Define consistent `Resource.identifier` rules in the OpenFn/OpenHIM mapper so repeated syncs update existing patients rather than creating duplicates.

## Field implementations | Adopted across multiple programs

This pattern has been implemented by multiple teams in the digital health ecosystem—including **SUMMIT Institute for Development** harmonizing non-FHIR field data into FHIR using **OpenFn**—as a practical bridge toward longitudinal patient analytics without disrupting existing frontline collection tools.

If your organization also runs a non-FHIR-to-FHIR pipeline feeding SQL-on-FHIR analytics, open an issue or pull request to add your group tag and share open mapping templates.
