# Feature Specification: Power BI Semantic Modeling & Deployment Agent

**Feature Branch**: `001-semantic-model-agent`
**Created**: 2026-02-04
**Status**: Draft
**Research**: [research.md](research.md)
**Input**: Create an autonomous, tool-enabled agent that designs, validates, and deploys Power BI semantic models (TMSL/TMDL) into Microsoft Fabric workspaces, accepting CSV/SQL/Lakehouse/Tableau metadata as inputs.

## Summary

An autonomous Fabric-native agent that accepts dataset schema artifacts and metadata, infers facts/dimensions and grain, generates production-ready Power BI semantic models (relationships, measures, hierarchies, annotations), validates them (anti-pattern detection, performance heuristics), optimizes for Direct Lake and Fabric, and deploys the finalized model to Fabric workspaces using Power BI / Fabric APIs. The Agent emits machine-readable validation and deployment reports and supports approval gates for production deployments.

## Personas

- **Primary User (P-001)**: Data/Analytics Engineer (builds and maintains semantic models and pipelines)
- **Secondary User (P-002)**: BI Analyst / Data Owner (reviews and approves production models)
- **Platform Operator (P-003)**: Platform / Workspace Admin who manages workspace approvals, RBAC, and deployment environments

## User Scenarios & Testing (mandatory)

### User Story 1 - Auto-design model draft (Priority: P1) | Persona: P-001

As a **Data Engineer**, I want the Agent to accept table schemas (CSV, SQL DDL, Lakehouse schema or Tableau TWB metadata) and produce a draft semantic model that identifies fact/dimensions, relationships, and candidate measures so that I can review and iterate rapidly.

**Why this priority**: Core value—automates the high-effort modeling step and enables rapid iteration.

**Independent Test**:
- Provide representative schema inputs and assert the draft model contains: primary fact table, at least one dimension table, relationships that match foreign-key patterns, and a non-empty set of measure candidates.

**Acceptance Scenarios**:
1. Given two tables with clear FK/PK relationship, when the Agent runs, then it identifies fact and dimension roles and produces a relationship linking them.
2. Given numeric columns and sample rows, when the Agent runs, then it proposes measures (sum, avg, count) and attaches column metadata where available.

---

### User Story 2 - Validate & flag anti-patterns (Priority: P1) | Persona: P-001

As a **Data Engineer**, I want the Agent to run static checks and heuristics that detect anti-patterns (circular relationships, high-cardinality join keys, wide tables, expensive calculated columns) so that I can correct design flaws before deployment.

**Independent Test**:
- Feed a schema with known anti-patterns and assert the validation report includes flagged items with actionable remediation suggestions.

**Acceptance Scenarios**:
1. Given a schema with a circular relationship, when validation runs, then the Agent flags the circular relationship and recommends denormalization or relationship removal.
2. Given a candidate measure that performs row-level operations causing high memory usage, when validation runs, then the Agent provides a complexity score and alternative measure approach.

---

### User Story 3 - Optimize & prepare for Direct Lake (Priority: P2) | Persona: P-001

As a **Data Engineer**, I want the Agent to recommend and apply optimizations for Direct Lake and Fabric (column pruning, aggregation strategies, star schema suggestions) so that the resulting model performs well in Fabric.

**Independent Test**:
- Given a wide source table with many nullable string columns, when optimization runs, then the Agent recommends column pruning and suggests an aggregated fact table for common query patterns.

**Acceptance Scenarios**:
1. Given a large fact table with high-cardinality timestamps, when optimization runs, then the Agent recommends partitioning or time-bucketing and shows expected benefits.

---

### User Story 4 - Dry-run and deploy with approvals (Priority: P1) | Persona: P-002

**Approval Workflow (chosen)**: GitHub PR approval with label. Production deploys require a PR labeled `approve-deploy` and a reviewer with approver privileges to complete the merge; the Agent will detect the label and proceed with `apply` mode after merge. This integrates with Git-centric workflows and provides an auditable approval trail.

As a **BI Analyst**, I want the Agent to create deployable TMSL/TMDL artifacts and perform a dry-run, then request approval for production deployments and execute deployment on approval, so that production changes are controlled.

**Independent Test**:
- Run a dry-run deployment; assert artifacts are generated and pre-deploy validations pass. Simulate approval and assert deployment completes and a deployment report is produced.

**Acceptance Scenarios**:
1. Given `deployment_mode=dry-run`, when deployment runs, then no changes are applied to Fabric; TMSL/TMDL artifacts and a validation report are returned.
2. Given `deployment_mode=apply` with approval granted, when deployment runs, then the Agent performs deployment, runs post-deploy checks, and returns success or diagnostics on failure.

---
## User Journey Visualization

```mermaid
flowchart LR
    subgraph "User Story 1 - Auto-design model draft"
        US1_S[Start] --> US1_A[Submit schema input] --> US1_E[Draft model produced]
    end
    subgraph "User Story 2 - Validate & flag anti-patterns"
        US2_S[Start] --> US2_A[Run validation checks] --> US2_E[Validation report produced]
    end
    subgraph "User Story 4 - Dry-run and deploy with approvals"
        US4_S[Start] --> US4_A[Dry-run artifacts] --> US4_B[Request approval] --> US4_C[Apply to workspace]
        US4_C --> US4_E[Post-deploy checks]
    end
```

---
## Edge Cases

- Missing or inconsistent schema metadata: Agent must request sample rows or default to conservative assumptions and document guessed types.
- Sensitive columns labeled by classification: Agent excludes or masks fields in exposed model layers by policy.
- Partial failures during deployment: Agent must provide deterministic diagnostic strings and a rollback or remediation plan. **Rollback policy (chosen)**: Emit a detailed rollback plan and support configurable auto/manual rollback. Default behavior for MVP is to emit the rollback plan and require manual confirmation to perform rollback; auto-rollback can be enabled per-workspace policy.

## Functional Requirements

- **FR-001**: The system MUST accept schema inputs in CSV schema + samples, SQL INFORMATION_SCHEMA exports, Lakehouse/Warehouse table schemas, and Tableau TWB-style metadata files.
- **FR-002**: The system MUST infer facts/dimensions, natural keys, and candidate relationships with traceable reasoning (explainability) for each inference.
- **FR-003**: The system MUST generate semantic model artifacts (TMSL/TMDL) including relationships, measures, hierarchies, annotations, display folders, and column metadata.
- **FR-004**: The system MUST run static validation checks and flag anti-patterns (circular relationships, high-cardinality join keys, wide tables, expensive calculated columns) with remediation guidance.
- **FR-005**: The system MUST optimize models for Direct Lake and Fabric best practices (column pruning, aggregation suggestions, partitioning/time-bucketing recommendations).
- **FR-006**: The system MUST produce machine-readable validation and deployment reports (JSON, YAML) and human-friendly summaries.
- **FR-007**: The system MUST support deployment modes: `dry-run`, `test`, `apply` and must require approval for `apply` to production workspaces per policy.
- **FR-008**: The system MUST use Fabric/Power BI APIs and SDKs to deploy models, verify deployment status, and run post-deploy health checks.
- **FR-009**: The system MUST authenticate via managed identity or service principal and use secure secret storage for credentials.
- **FR-010**: The system MUST produce unit/contract tests for generated measures and key queries when sample data is available.

## Key Entities

- **SourceTable**: name, columns[{name, type, sampleValues, classification}], rowCount, cardinalityProfile
- **SemanticModel**: version, tables[], relationships[], measures[], hierarchies[], annotations[]
- **DeploymentJob**: id, targetWorkspace, artifacts[], status, logs, diagnostics

## Entity Relationships

```mermaid
erDiagram
    SOURCETABLE ||--o{ SEMANTICMODEL : "contributes_to"
    SEMANTICMODEL ||--o{ DEPLOYMENTJOB : "deployed_by"

    SOURCETABLE {
        string name PK
        integer rowCount
        string schemaSource
    }
    SEMANTICMODEL {
        string id PK
        string version
    }
    DEPLOYMENTJOB {
        string id PK
        string status
    }
```

## Requirements Rationale & Assumptions

- Assumption: Input schemas are sufficiently descriptive or sample rows can be provided on request. If not available, Agent will make conservative inference and mark fields for human review.
- Assumption: Fabric workspace access and deployment permissions are configured via managed identities or service principals prior to production runs.
- Clarification priority: Production deploy approvals and policy—default is: production `apply` operations MUST require explicit human approval.

## Success Criteria

- **SC-001**: For a benchmark corpus of representative datasets, the Agent correctly identifies fact/dimension roles and primary grain for >= 90% of cases.
- **SC-005 (Performance)**: Inference and validation SHOULD complete within **5 minutes** for a 100-table schema (balanced target). Actual timings will be recorded and targets refined from benchmarking results.
- **SC-002**: Validation coverage: For provided datasets with intentional anti-patterns, the Agent flags >= 95% of target issues.
- **SC-003**: Deployment reliability: Dry-run artifacts generation succeeds in 100% of runs; dev/staging `apply` succeeds in >= 95% of runs; production `apply` executes only after approvals.
- **SC-004**: Observability: Every run emits a machine-readable validation and deployment report; telemetry links are provided for troubleshooting.

## Out of Scope

- Automated semantic reconciliation across multiple, conflicting source systems (multi-source canonicalization) is P2+ and not required for initial MVP.
- Automated generation of complex DAX optimizations for every edge-case (only suggested patterns and tests are required for MVP).

## Integration & External Dependencies

- Fabric / Power BI REST APIs (TMSL/TMDL import/export, dataset operations)
- Secure secret store (Azure Key Vault or equivalent)
- CI/CD (GitHub Actions / Azure Pipelines for deployment orchestration)

## Ambiguity Scan Summary

1. Functional Scope & Behavior: Clear
2. Domain & Data Model: Clear
3. Interaction & UX Flow: Resolved — **Approval workflow: GitHub PR approval with label** (Q1=A)
4. Non-Functional Quality Attributes: Resolved — **Performance target: ≤ 5 minutes for a 100-table schema** (Q2=B)
5. Integration & External Dependencies: Clear
6. Edge Cases & Failure Handling: Resolved — **Rollback policy: Emit rollback plan; configurable auto/manual; default manual** (Q3=C)
7. Constraints & Tradeoffs: Partial (scope tradeoffs documented in Out of Scope)
8. Terminology & Consistency: Clear

All previously pending clarifications have been resolved and recorded above.

---

## Research

_No prior research artifacts found for this feature._

---

**Next Steps:** Run `/doit.planit` to create an implementation plan and include the Constitution Check gate.
