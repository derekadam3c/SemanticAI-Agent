# Implementation Plan: Power BI Semantic Modeling & Deployment Agent

**Branch**: `001-semantic-model-agent` | **Date**: 2026-02-04 | **Spec**: `spec.md`
**Input**: Feature specification from `/specs/001-semantic-model-agent/spec.md`

**Note**: This plan follows the project's Constitution principles (Fabric-first modeling, autonomy with human-in-the-loop for production, observability, and secure secret management).

## Summary

Implement an autonomous, Foundry-orchestrated agent written primarily in Python that ingests dataset schemas and metadata, infers semantic models, validates and optimizes them for Microsoft Fabric and Direct Lake, and deploys TMSL/TMDL artifacts to Fabric workspaces via the Fabric/Power BI APIs. Deliverables include model artifacts (TMSL/TMDL and metadata JSON), machine-readable validation/deployment reports, and CI-driven dry-run + staged deployments with approval gates for production.

## Technical Context

**Language/Version**: Python 3.11 (recommended)
**Primary Dependencies**: pandas, pyarrow, SQLAlchemy (schema introspection helpers), pydantic (schemas), fastapi (HTTP/CLI service), msal / azure-identity (auth), azure-keyvault-secrets, requests (or `msrest`), fabric/powerbi SDK or direct REST client wrapper, pytest (testing), rich/structlog (structured logging), click/typer for CLI
**Storage**: Artifacts (TMSL/TMDL and metadata) persisted to Azure Blob Storage or Git (artifact registry) depending on deployment mode; local cache for ephemeral runs.
**Testing**: pytest for unit/integration; contract tests for generated measures and queries using sample data; end-to-end staging deploy tests against a dev Fabric workspace.
**Target Platform**: Linux container (Docker), designed to run in Foundry orchestrated agents or as a GitHub Actions job.
**Project Type**: single (library + agent runner + optional HTTP/CLI shim)
**Performance Goals**: Process schema-only inputs within seconds; full model inference for typical schemas (<100 tables, <100 columns/table) within 2–5 minutes; scale to larger sources using sampling and incremental processing.
**Constraints**: Fabric API throttling (handle 429), workspace RBAC constraints, limited TMSL import quotas. Respect data classification and least privilege.
**Scale/Scope**: Initial MVP targets single workspace deploys; support for multi-workspace and multi-tenant usage in later phases.

## Architecture Overview

```mermaid
flowchart TD
    subgraph "Presentation"
        CLI[CLI / HTTP API]
    end
    subgraph "Application"
        AGENT[Agent Runner]
        MODELER[Modeler Service]
        VALIDATOR[Validator Service]
        OPTIMIZER[Optimizer Service]
        DEPLOYER[Deployer Service]
        AUDIT[Audit & Telemetry]
    end
    subgraph "Data"
        ARTIFACTS[(Artifact Store - Blob/Git)]
        KV[(Key Vault / Secret Store)]
        FABRIC[Fabric APIs]
    end
    CLI --> AGENT --> MODELER --> VALIDATOR --> OPTIMIZER --> DEPLOYER --> FABRIC
    DEPLOYER --> ARTIFACTS
    AGENT --> AUDIT --> ARTIFACTS
    AGENT --> KV
```

## Component Dependencies

```mermaid
flowchart TD
    MODELER[Modeler] --> VALIDATOR[Validator]
    VALIDATOR --> OPTIMIZER[Optimizer]
    OPTIMIZER --> DEPLOYER[Deployer]
    DEPLOYER --> FABRIC[Fabric API]
    DEPLOYER --> ARTIFACTS[Artifact Store]
    AGENT[Agent Runner] --> AUDIT[Audit Service]
```

## Constitution Check

GATE: Must pass before Phase 0 research.

- Autonomy & Tooling: OK — plan supports autonomous runs with approval gates for production.
- Fabric-First: OK — design prioritizes TMSL/TMDL artifacts and Direct Lake optimizations.
- Data Governance & Security: OK — uses Key Vault and managed identity patterns; production deploys require approval.
- Observability & Testing: OK — plans for validation reports, telemetry, and unit/contract tests.
- Idempotence & Versioning: OK — artifacts versioned and deployments designed to be idempotent where possible.

No gate violations found.

## Project Structure

```text
specs/001-semantic-model-agent/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output (skeleton created)
├── quickstart.md        # Phase 1 output (skeleton)
├── contracts/           # Phase 1 output (OpenAPI contracts)
└── tasks.md             # Phase 2 output (generated via /doit.taskit)
```

**Structure Decision**: Single Python service + lightweight CLI. Source layout:

```text
src/
├── agent/               # runner, orchestration, CLI
├── modeler/             # schema analysis, inference heuristics
├── validator/           # anti-pattern checks, validation rules
├── optimizer/           # Direct Lake & Fabric optimizations
├── deployer/            # Fabric API integration, TMSL/TMDL generation
├── artifacts/           # artifact serialization helpers
└── tests/
```

## Phase 0: Outline & Research (deliverable: `research.md`)

Research tasks (priority order):

1. Research Fabric & Power BI API best practices for importing TMSL/TMDL and handling dataset refreshes (Task: "Fabric TMSL import patterns")
2. Research Direct Lake optimization patterns and recommendations (Task: "Direct Lake optimization checklist")
3. Define anti-pattern detection heuristics and scoring rubric (Task: "Anti-pattern heuristics & scoring")
4. Define explainability and traceability model for inferences (Task: "Inference traceability format")
5. Benchmark dataset corpus and performance targets (Task: "Benchmark datasets & targets")
6. Define security & approval workflow patterns (Task: "Production approval & audit trail")
7. Investigate sample DAX generation patterns and test generation for measures (Task: "Measure contract generation")
8. Confirm best SDKs/libraries for Fabric/Power BI integration (Task: "Fabric SDK survey")

**Output**: `research.md` with decisions, rationale, and alternatives.

## Phase 1: Design & Contracts (deliverables: `data-model.md`, `/contracts/*`, `quickstart.md`)

Planned work:

- Generate `data-model.md` (entities: SourceTable, SemanticModel, DeploymentJob, ValidationReport, ApprovalRecord)
- Produce OpenAPI contract with endpoints:
  - POST /ingest-schema
  - POST /generate-draft
  - POST /validate-draft
  - POST /optimize-model
  - POST /dry-run-deploy
  - POST /deploy (requires approval record for production)
  - GET /deployment-status/{id}
- Quickstart: CLI + GitHub Actions example showing dry-run in PR and staging deploy in CI with approval required for production.
- Add contract tests and example sample data for measure validation.

## Agent Context Update

Run `.doit/scripts/bash/update-agent-context.sh claude` (or the appropriate agent) to refresh agent prompts and ensure new plan-level concepts are included in the agent's context files.

## Phase 2 (brief)

- Generate `tasks.md` from this plan (using `/doit.taskit`) and include implementation tasks per user story.

---

## Appendix: Risks & Mitigations

- Fabric API throttling / rate limiting → implement retries with exponential backoff and idempotent operations.
- Inaccurate schema inference on noisy data → require sample rows and surface uncertainty with clear remediation steps.
- Sensitive data exposure → enforce classification-aware masking and honor workspace RBAC.

---

## Output

- Plan written to `specs/001-semantic-model-agent/plan.md` (this file)
- Research tasks written to `specs/001-semantic-model-agent/research.md`
- Data-model skeleton at `specs/001-semantic-model-agent/data-model.md`

**Next Steps**: Run `/doit.taskit` to convert the Phase 1 and Phase 2 items into executable tasks and begin implementation.
