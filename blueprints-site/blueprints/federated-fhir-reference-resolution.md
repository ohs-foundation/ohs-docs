---
id: BP-02
title: Cross-Server Reference Resolution in Federated FHIR Platforms
status: reference
order: 1
featured: false
question: >
  How do we synchronize clinical FHIR resources across autonomous servers when
  local Resource.id keys differ between nodes?
summary: >
  Use the OHS FHIR Info Gateway as a stateless perimeter proxy with a custom
  AccessChecker plugin and sub-2ms Redis lookup to rewrite local references via
  canonical business identifiers (illustrated with Indonesia's SATUSEHAT national
  FHIR platform and NIK) without modifying backend stores.
category: Federation & Ingress
systems:
  - OHS FHIR Info Gateway
  - HAPI FHIR
  - Google Cloud Healthcare API
  - SATUSEHAT
  - Redis
origin: "Community question (LinkedIn) · Federated FHIR Interoperability & Ingress Translation"
cover:
  from: "#5A44C4"
  to: "#2D86C4"
  image: "assets/covers/federated-fhir-reference-resolution.svg"
diagram:
  image: "assets/diagrams/federated-fhir-reference-resolution-ingress.svg"
  caption: "Top: direct sync fails with 400/422 due to mismatched local IDs. Bottom: OHS FHIR Info Gateway rewrites references in-flight using Redis."
kpis:
  - { value: "< 2 ms", label: "Redis key-value reference resolution on the synchronous ingress path" }
  - { value: "< 5 ms", label: "Total gateway translation overhead without modifying client apps or target stores" }
  - { value: "Zero", label: "Backend FHIR engine modifications required (works with HAPI FHIR and Cloud Healthcare API)" }
links:
  - { label: OHS FHIR Info Gateway, url: "https://github.com/ohs-foundation/fhir-gateway", primary: true }
  - { label: Privacy & Sync Proxy Docs, url: "https://docs.ohs.foundation/overview/architecture-samples/" }
  - { label: SATUSEHAT NIK Identifier, url: "https://fhir.kemkes.go.id/id/nik" }
---

{{kpis}}

## 1. Problem statement | The Broken Reference Dilemma

> **Illustrative Country Context (Indonesia):** This architecture applies to any federated FHIR ecosystem. Throughout this blueprint, **Indonesia** is used as a concrete example with the following national terms:
>
> - **Puskesmas**: Primary care clinics (Indonesia's public community health centers).
> - **SATUSEHAT**: Indonesia's National FHIR platform, operated by the Ministry of Health.
> - **NIK**: Indonesia's National Identity Number, used as the canonical business identifier across nodes.

In a federated healthcare ecosystem—such as a national or regional FHIR data-sharing network connecting hospitals, primary care clinics (e.g., **Puskesmas** in Indonesia), and public health registries—independent FHIR servers maintain autonomous databases.

A fundamental constraint of HL7 FHIR is:

- **Logical Resource IDs** (`Resource.id`) are ephemeral and server-local.
- **Business Identifiers** (`Resource.identifier`) are persistent and canonical across organizational boundaries.

When an electronic medical record (EMR) or server node **Server A** synchronizes clinical data (such as an `Encounter`, `Observation`, or `Condition`) to **Server B**:

1. The resource on Server A references a local actor, e.g., `Encounter.participant.individual.reference = "Practitioner/abc"`.
2. That same practitioner exists on Server B, but was assigned a different local database key, e.g., `Practitioner/xyz`.
3. If Server A submits the `Encounter` as-is, Server B rejects the payload with `400 Bad Request` or `422 Unprocessable Entity` due to a referential integrity violation (`Practitioner/abc` does not exist on Server B).

Attempting to coordinate auto-increment IDs or global UUIDs across independent systems violates server encapsulation and introduces brittle multi-master database synchronization challenges.

## 2. Pattern comparison | Three approaches to cross-server references

| Pattern | Mechanism | Best Used When | Trade-offs & Limitations |
| --- | --- | --- | --- |
| **1. Conditional References** | Client submits a transaction bundle with `reference:` <code>"Practitioner?identifier=system&#124;value"</code>. | Target server natively supports conditional reference resolution during transaction processing. | Increases backend CPU/DB lookup load on every bundle; requires modifying client serializers; may fail on non-transactional endpoints. |
| **2. Logical / Identifier-Only References** | Resource omits literal reference and populates `Reference.identifier` (`system`, `value`). | Cross-border or cross-institutional query where target servers do not enforce local foreign keys. | Breaks chained search queries (`Encounter?participant=Practitioner/123`), reverse includes (`_revinclude`), and standard UI resource link resolution. |
| **3. Perimeter Ingress Translation (Recommended)** | An ingress reverse proxy or mediator intercepts payloads, resolves the canonical identifier, and rewrites local IDs in-flight. | High-throughput federated sync, heterogeneous FHIR engines, and zero-modification backend deployments. | Requires a low-latency key-value mapping cache (e.g., Redis) and out-of-band master registry pre-seeding. |

## 3. Reference architecture | Perimeter Translation via OHS FHIR Info Gateway

The recommended approach in the Open Health Stack (OHS) ecosystem utilizes the **OHS FHIR Info Gateway** (`fhir-gateway`) as an ingress translation proxy positioned immediately in front of the backend FHIR store (e.g., HAPI FHIR or Google Cloud Healthcare API).

{{diagram}}

### Design principles

- **The Golden Business Identifier**: All practitioners across all nodes share an authoritative canonical identifier populated in `Practitioner.identifier`. In our Indonesia example, this is the SATUSEHAT (National FHIR platform) Practitioner ID or **NIK** (`https://fhir.kemkes.go.id/id/nik`).
- **Stateless Ingress Proxying**: The gateway remains stateless and performant. It does not perform multi-step REST orchestrations or external network calls on the synchronous data ingestion path.
- **Decoupled Control & Data Planes**: Master data reconciliation occurs out-of-band. Practitioners are synchronized asynchronously, ensuring the gateway's local cache is always warm.

## 4. Implementation | Custom OHS AccessChecker Plugin & Redis Mapping

### Ingress Interceptor with RequestMutation

The OHS FHIR Info Gateway provides an `AccessChecker` Plugin Framework that intercepts incoming REST payloads and performs in-flight resource mutation via `RequestMutation` prior to forwarding them to the backend FHIR store:

```java
package org.openhealthstack.gateway.plugin.interceptor;

import ca.uhn.fhir.rest.api.RestOperationTypeEnum;
import com.google.common.base.Strings;
import org.hl7.fhir.r4.model.Bundle;
import org.hl7.fhir.r4.model.Encounter;
import org.hl7.fhir.r4.model.Reference;
import org.hl7.fhir.r4.model.Resource;
import org.openhealthstack.gateway.accesschecker.AccessChecker;
import org.openhealthstack.gateway.accesschecker.AccessDecision;
import org.openhealthstack.gateway.accesschecker.AllowedAccessDecision;
import org.openhealthstack.gateway.accesschecker.RequestDetailsReader;
import org.openhealthstack.gateway.accesschecker.RequestMutation;

import java.util.Optional;

public class ReferenceTranslationAccessChecker implements AccessChecker {

  private final IdMappingService mappingService;

  public ReferenceTranslationAccessChecker(IdMappingService mappingService) {
    this.mappingService = mappingService;
  }

  @Override
  public AccessDecision checkAccess(RequestDetailsReader requestDetails) {
    // Allow request passage to inspection
    return new AllowedAccessDecision();
  }

  @Override
  public RequestMutation getRequestMutation(RequestDetailsReader requestDetails) {
    RestOperationTypeEnum op = requestDetails.getRestOperationType();
    if (op != RestOperationTypeEnum.CREATE
        && op != RestOperationTypeEnum.UPDATE
        && op != RestOperationTypeEnum.TRANSACTION) {
      return RequestMutation.builder().build();
    }

    Resource resource = requestDetails.getResource();
    if (resource == null) {
      return RequestMutation.builder().build();
    }

    boolean mutated = false;
    if (resource instanceof Encounter) {
      mutated = rewriteEncounter((Encounter) resource);
    } else if (resource instanceof Bundle) {
      mutated = rewriteBundle((Bundle) resource);
    }

    if (mutated) {
      return RequestMutation.builder().resource(resource).build();
    }
    return RequestMutation.builder().build();
  }

  private boolean rewriteEncounter(Encounter encounter) {
    boolean modified = false;
    for (Encounter.EncounterParticipantComponent participant : encounter.getParticipant()) {
      Reference ref = participant.getIndividual();
      if (ref != null && ref.hasReference() && ref.getReference().startsWith("Practitioner/")) {
        String sourceLocalId = ref.getReference().substring("Practitioner/".length());
        Optional<String> targetLocalId =
            mappingService.resolveTargetId("Practitioner", sourceLocalId);
        if (targetLocalId.isPresent()) {
          ref.setReference("Practitioner/" + targetLocalId.get());
          modified = true;
        }
      }
    }
    return modified;
  }

  private boolean rewriteBundle(Bundle bundle) {
    boolean modified = false;
    for (Bundle.BundleEntryComponent entry : bundle.getEntry()) {
      if (entry.hasResource() && entry.getResource() instanceof Encounter) {
        if (rewriteEncounter((Encounter) entry.getResource())) {
          modified = true;
        }
      }
    }
    return modified;
  }
}
```

### Caching & Resolution Service

The `IdMappingService` queries an in-memory key-value store (e.g., Redis cluster) using a composite key:

```text
Redis Key:   map:practitioner:server_a:abc        ->  Value: xyz
```

Alternatively, when resolving directly by canonical national identifier (NIK):

```text
Redis Key:   practitioner:nik:3171234567890001   ->  Value: xyz
```

Querying local memory or Redis ensures reference resolution completes in under 2 milliseconds, maintaining gateway proxy performance.

## 5. Operational caveats | Four production risks and mitigations

Deploying reference mutation inside a reverse proxy requires addressing four critical operational caveats:

| Caveat | Impact & Risk | Mitigation Strategy |
| --- | --- | --- |
| **1. The "Missing Record" Latency Trap** | Holding the gateway thread to query a national registry (e.g., SATUSEHAT) and execute a `POST /Practitioner` when a record is missing on Server B causes timeouts, connection pool exhaustion, and cascading failures under load. | Strictly decouple creation from ingestion. The Gateway must fail fast (`422 Unprocessable Entity` with `OperationOutcome`: Practitioner `[NIK]` not registered on target server) or forward to an asynchronous dead-letter queue. |
| **2. Bundle Traversal Overhead** | Clinical data frequently syncs as 50+ resource transaction bundles. Full deserialization, traversal, mutation, and re-serialization of every nested node adds CPU and GC pressure. | Restrict traversal strictly to targeted resource types (`Encounter`, `Observation`, `Procedure`, `Immunization`). Utilize streaming JSON parsers (e.g., Jackson tree mutation) where possible. |
| **3. Cache Invalidation & Stale Mappings** | If a practitioner's master identity merges, updates, or splits in the national registry, a stale cache routes references to deprecated local IDs. | Configure conservative TTLs on mapping keys (e.g., 2–6 hours) and subscribe the cache to Change Data Capture (CDC) or webhook events from Server B's practitioner store. |
| **4. Cryptographic Signature Invalidation** | Modifying JSON bytes in-flight breaks digital signatures or hashes attached to clinical documents (e.g., signed `Composition` or FHIR `Provenance`). | Verify cryptographic signatures at the envelope/transport level before gateway entry, or record the original reference inside `Provenance.entity` while rewriting operational pointers. |

## 6. Operational blueprint | End-to-End Control Plane & Data Plane

{{diagram:assets/diagrams/federated-fhir-reference-resolution-ops.svg|Control plane pre-seeding from SATUSEHAT and sub-5ms data plane ingress rewriting}}

For robust production operations in federated deployments:

1. **Pre-Seeding**: Practitioner identities are mirrored to Server B asynchronously via background control-plane workers from the national health provider registry (for example, Indonesia's **SATUSEHAT** National FHIR platform).
2. **Cache Warming**: The mapping cache (`NIK -> Server B ID`) is populated and refreshed continuously out-of-band.
3. **Ingress Rewriting**: The OHS FHIR Info Gateway smoothly translates incoming clinical references at sub-5ms latency without requiring modifications to client applications or the backend FHIR store.
