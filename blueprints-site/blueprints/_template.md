---
# Copy this file to blueprints/<your-slug>.md and fill it in.
# Files whose names start with "_" are not published.

id: BP-XX
title: Short, descriptive blueprint title
# One of: field-proven | pilot | reference | concept
#   field-proven - Implemented in live deployments (requires non-empty implementers list)
#   pilot        - Under development / in pilot (requires non-empty implementers list)
#   reference    - Reviewed reference architecture with concrete patterns/code
#   concept      - Early pattern exploring an open architectural question
status: concept
order: 10
featured: false

question: >
  What concrete architectural question does this blueprint answer?

summary: >
  One or two sentences summarizing the pattern, trade-offs, and outcome.

category: Hybrid & Coexistence
systems:
  - HL7 FHIR R4
  - OHS FHIR Info Gateway

# Required when status is field-proven or pilot:
implementers: []
implementers_status: ""   # optional, e.g. "To be confirmed"
project: ""
deployment_context: ""
origin: ""

cover:
  from: "#07858A"
  to: "#5A44C4"
  image: "assets/covers/your-slug.svg"

diagram:
  image: "assets/diagrams/your-slug-arch.svg"
  caption: "End-to-end schematic of the architecture."

video:
  url: ""
  title: ""
  caption: ""

kpis:
  - { value: "Metric", label: "What it measures" }

links:
  - { label: Related docs, url: "https://docs.ohs.foundation", primary: true }
---

{{kpis}}

## Problem statement | What architectural dilemma does this solve?

Describe the deployment constraint or integration gap.

## Architecture | How the components fit together

{{diagram}}

## Trade-offs & caveats | Operational constraints to plan for

Document failure modes, latency, or governance caveats.
