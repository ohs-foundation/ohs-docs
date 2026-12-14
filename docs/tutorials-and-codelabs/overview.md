---
id: overview
title: Tutorials and Codelabs
description: Step-by-step tutorials, codelabs, and hands-on developer guides for Open Health Stack.
slug: /tutorials-and-codelabs/
sidebar_label: Overview
sidebar_position: 1
guide_type: Hub
guide_status: ready
repository: ohs-player
---

## Hands-on learning paths

Here you can find guided tutorials and hands-on codelabs to help engineering teams, health informaticians, and enterprise architects build with foundational libraries and the reference platform.

Each module focuses on a concrete technical capability, complete with prerequisites, runnable code snippets, and expected outcomes.

## KMP FHIR SDK

Learn the core storage, sync, and form-capture layers of the [Kotlin Multiplatform (KMP) FHIR SDK](/fhir-foundations/kmp-fhir-sdk/) across Android, iOS, desktop, and web.

| Learning module | Type | What you build | Link |
| --- | --- | --- | --- |
| Manage FHIR Resources | Codelab | A Kotlin Multiplatform app that syncs patients with a FHIR server, updates them locally, and searches them | [Start codelab](/tutorials-and-codelabs/engine/) |
| Capture and Process Health Data | Codelab | A Kotlin Multiplatform app that renders a FHIR Questionnaire and extracts a Patient resource | [Start codelab](/tutorials-and-codelabs/data-capture/) |

## Info Gateway

| Learning module | Type | What you build | Link |
| --- | --- | --- | --- |
| Info Gateway Getting Started | Setup guide | Standalone Info Gateway build, upstream FHIR store setup, and token validation | [Start guide](/tutorials-and-codelabs/info-gateway-getting-started/) |
| Run Info Gateway in Docker | Tutorial | Local containerized Info Gateway stack with Keycloak and HAPI FHIR | [Start tutorial](/tutorials-and-codelabs/info-gateway-docker/) |
| Create an Access Checker Plugin | Tutorial | Custom Java access checker and factory plugin for fine-grained authorization | [Start tutorial](/tutorials-and-codelabs/info-gateway-access-checker/) |
| Gateway Security and Access Rules | Codelab | Role-based Spring Boot access control plugins and custom REST endpoints | [Start codelab](/tutorials-and-codelabs/gateway-access-rules/) |

## FHIR Data Pipes

| Learning module | Type | What you build | Link |
| --- | --- | --- | --- |
| Streaming Analytics with SQL-on-FHIR | Tutorial | Relational database views and Apache Superset dashboards | [Start tutorial](/tutorials-and-codelabs/sql-on-fhir-analytics/) |
| Analytics Test Servers Setup | Tutorial | Local HAPI FHIR and OpenMRS test containers preloaded with synthetic data | [Start tutorial](/tutorials-and-codelabs/data-pipes-test-servers/) |
| Single Machine Analytics Deployment | Tutorial | Pipeline controller, Apache Spark SQL, and PostgreSQL flattened views | [Start tutorial](/tutorials-and-codelabs/data-pipes-single-machine/) |
| Pipelines Controller with HAPI FHIR | Tutorial | Spring Boot batch transformation management and Parquet file generation | [Start tutorial](/tutorials-and-codelabs/data-pipes-try-controller/) |
| Parquet Visualization in Superset | Tutorial | Connect Apache Superset to Spark SQL and assemble indicator dashboards | [Start tutorial](/tutorials-and-codelabs/data-pipes-superset/) |
| GCP FHIR Store and BigQuery Sink | Tutorial | Google Cloud Healthcare API FHIR store with BigQuery streaming export | [Start tutorial](/tutorials-and-codelabs/data-pipes-gcp-fhirstore/) |

## Web Portal

Run, configure and extend the [Web Portal](/components/web-portal/), the administration interface for the reference environment.

| Learning module | Type | What you build | Link |
| --- | --- | --- | --- |
| Run the Web Portal from Source | Codelab | The Portal development server against a local HAPI FHIR server and Keycloak, with sample data | [Start codelab](/tutorials-and-codelabs/web-portal-run-from-source/) |
| Configure Without a Rebuild | Codelab | A deployment's name, colours, sidebar, flags, permissions, copy and dashboard set from one JSON document | [Start codelab](/tutorials-and-codelabs/web-portal-configure/) |
| Setup Wizard | Codelab | A location hierarchy, an organisation and a care team committed in one transaction | [Start codelab](/tutorials-and-codelabs/web-portal-setup-wizard/) |
| Set Up Users | Codelab | Users that exist in Keycloak and as FHIR Practitioners, with their assignments | [Start codelab](/tutorials-and-codelabs/web-portal-users/) |
| Write an Extension | Codelab | Pages, a sidebar entry, dashboard widgets, a row action and a form from one manifest | [Start codelab](/tutorials-and-codelabs/web-portal-extension/) |

## OHS Player Reference Toolkit

| Learning module | Type | What you build | Link |
| --- | --- | --- | --- |
| Zero-Code Screen Configuration | Tutorial | Dynamic patient registers and profile screens configured in FHIR | [Start tutorial](/tutorials-and-codelabs/zero-code-screens/) |

## Video walkthroughs

| Video resource | Focus | Expected duration | Link |
| --- | --- | --- | --- |
| OHS Player V1.0.0 Alpha Demo | End-to-end frontline client, web admin portal, and analytics | 10 minutes | [Watch demonstration ↗](https://youtu.be/GMqFtlKE5kQ?si=z0I0JHLg6EyxIwst) |
| How to Get Started with Open Health Stack | Introductory architectural walkthrough of foundational components | 8 minutes | [Watch on YouTube ↗](https://www.youtube.com/watch?v=aPRvy7-hlgU) |

## Suggested progression by role

- **Multiplatform, mobile, and web developers** can begin with the [FHIR Engine Codelab](/tutorials-and-codelabs/engine/) and proceed to the [Data Capture Codelab](/tutorials-and-codelabs/data-capture/).
- **Web developers working on the Portal** can begin with [Run the Web Portal from Source](/tutorials-and-codelabs/web-portal-run-from-source/), then [Configure Without a Rebuild](/tutorials-and-codelabs/web-portal-configure/) and [Write an Extension](/tutorials-and-codelabs/web-portal-extension/).
- **Backend and DevOps engineers** can explore [Info Gateway Getting Started](/tutorials-and-codelabs/info-gateway-getting-started/), [Run Info Gateway in Docker](/tutorials-and-codelabs/info-gateway-docker/), [Create an Access Checker Plugin](/tutorials-and-codelabs/info-gateway-access-checker/), or try the [Gateway Security Codelab](/tutorials-and-codelabs/gateway-access-rules/).
- **Health informaticians and data analysts** can progress through [Streaming Analytics with SQL-on-FHIR](/tutorials-and-codelabs/sql-on-fhir-analytics/), [Analytics Test Servers Setup](/tutorials-and-codelabs/data-pipes-test-servers/), [Single Machine Analytics Deployment](/tutorials-and-codelabs/data-pipes-single-machine/), and [Parquet Visualization in Superset](/tutorials-and-codelabs/data-pipes-superset/).
