# Implementation Tasks: Power BI Semantic Modeling & Deployment Agent

**Feature**: `001-semantic-model-agent`  
**Generated**: 2026-02-04  
**Status**: Ready for Implementation  

---

## Overview

Implementation is organized into **6 phases** spanning 4 user stories. Total task count: **38 tasks**.

**MVP Scope**: User Stories 1 & 2 (P1: Auto-design + Validation). Estimated delivery: **2 weeks**.

---

## Task Dependencies Flowchart

<!-- BEGIN:AUTO-GENERATED section="task-dependencies" -->
```mermaid
flowchart TD
    subgraph "Phase 1: Setup & Infrastructure"
        T001["T001: Project init & structure"]
        T002["T002: [P] Config & logging setup"]
        T003["T003: [P] Data model classes & entities"]
    end

    subgraph "Phase 2: Core Services Foundation"
        T004["T004: Core schemas & validation"]
        T005["T005: [P] Artifact storage abstraction"]
        T006["T006: [P] Telemetry & audit logging"]
        T007["T007: Authentication & Key Vault"]
    end

    subgraph "Phase 3: User Story 1 (P1) - Auto-design"
        T008["T008: [US1] Modeler service skeleton"]
        T009["T009: [P] [US1] Fact/dimension inference heuristics"]
        T010["T010: [P] [US1] Relationship detection via FK/PK patterns"]
        T011["T011: [P] [US1] Measure candidate generation"]
        T012["T012: [US1] Inference traceability objects"]
        T013["T013: [US1] Unit tests for modeler (70% coverage)"]
        T014["T014: [US1] CLI command: infer"]
        T015["T015: [US1] OpenAPI route: POST /models"]
    end

    subgraph "Phase 4: User Story 2 (P1) - Validation"
        T016["T016: [US2] Validator service skeleton"]
        T017["T017: [P] [US2] Circular relationship detection"]
        T018["T018: [P] [US2] Cardinality & join key checks"]
        T019["T019: [P] [US2] Wide table & performance warnings"]
        T020["T020: [P] [US2] Data governance rules (PII, classification)"]
        T021["T021: [US2] Validation report generation"]
        T022["T022: [US2] Unit tests for validator (70% coverage)"]
        T023["T023: [US2] CLI command: validate"]
        T024["T024: [US2] OpenAPI route: POST /models/{modelId}/validate"]
    end

    subgraph "Phase 5: User Story 3 (P2) - Optimization"
        T025["T025: [US3] Optimizer service skeleton"]
        T026["T026: [P] [US3] Column pruning recommendations"]
        T027["T027: [P] [US3] Aggregation & star schema suggestions"]
        T028["T028: [P] [US3] Direct Lake optimization hints"]
        T029["T029: [US3] Optimization report generation"]
        T030["T030: [US3] Unit tests for optimizer (60% coverage)"]
        T031["T031: [US3] CLI command: optimize"]
        T032["T032: [US3] OpenAPI route: POST /models/{modelId}/optimize"]
    end

    subgraph "Phase 6: User Story 4 (P1) - Deployment & Approval"
        T033["T033: [US4] Deployer service skeleton"]
        T034["T034: [P] [US4] TMSL/TMDL artifact generation"]
        T035["T035: [P] [US4] Fabric API client wrapper"]
        T036["T036: [US4] GitHub PR approval detection (label)"]
        T037["T037: [US4] Deployment job orchestration"]
        T038["T038: [US4] Unit tests for deployer (60% coverage)"]
    end

    subgraph "Phase 7: Integration & Polish"
        T039["T039: Agent runner integration (all services)"]
        T040["T040: [P] FastAPI routes & error handling"]
        T041["T041: [P] CLI wrapper & command routing"]
        T042["T042: End-to-end tests (schema → validation → deployment)"]
        T043["T043: Performance benchmarking (100-table schema)"]
    end

    T001 --> T002 & T003
    T002 & T003 --> T004 --> T005 & T006
    T005 & T006 --> T007
    T007 --> T008
    T008 --> T009 & T010 & T011
    T009 & T010 & T011 --> T012 --> T013 --> T014 & T015
    T007 --> T016
    T016 --> T017 & T018 & T019 & T020
    T017 & T018 & T019 & T020 --> T021 --> T022 --> T023 & T024
    T007 --> T025
    T025 --> T026 & T027 & T028
    T026 & T027 & T028 --> T029 --> T030 --> T031 & T032
    T007 --> T033
    T033 --> T034 & T035
    T034 & T035 --> T036 --> T037 --> T038
    T014 & T015 & T023 & T024 & T031 & T032 & T038 --> T039
    T039 --> T040 & T041
    T040 & T041 --> T042 --> T043
```
<!-- END:AUTO-GENERATED -->

---

## Phase Timeline

<!-- BEGIN:AUTO-GENERATED section="phase-timeline" -->
```mermaid
gantt
    title Implementation Phases & Timeline
    dateFormat YYYY-MM-DD

    section Phase 1: Setup
    Project init & structure    :a1, 2026-02-05, 1d

    section Phase 2: Foundation
    Core services setup         :b1, after a1, 2d

    section Phase 3: US1 (P1)
    Auto-design model draft     :c1, after b1, 4d

    section Phase 4: US2 (P1)
    Validation & anti-patterns  :d1, after c1, 4d

    section Phase 5: US3 (P2)
    Direct Lake optimization    :e1, after d1, 3d

    section Phase 6: US4 (P1)
    Deployment & approval       :f1, after e1, 3d

    section Phase 7: Integration
    Integration & polish        :g1, after f1, 2d
```
<!-- END:AUTO-GENERATED -->

**Estimated Duration**: 19 days (3-4 weeks with team parallelization)

---

## Phase 1: Setup & Infrastructure

### Summary
Initialize project structure, configure logging and telemetry, and define core data model classes.

**Test Criteria**: Project builds without errors; core imports resolve; configuration loads from environment.

---

- [X] **T001** Create project structure per implementation plan in `src/agent`, `src/modeler`, `src/validator`, `src/optimizer`, `src/deployer`, `src/artifacts`, `src/core`, `tests/unit`, `tests/integration`, `tests/contracts`

- [X] **T002** [P] Configure structured logging (structlog) and add debug/info/error levels in `src/core/logging.py`

- [X] **T003** [P] Create Pydantic data model classes for all entities (SourceSchema, SourceTable, Column, SemanticModel, ModelTable, Relationship, Measure, Hierarchy, ValidationReport, ValidationIssue, DeploymentJob, ApprovalRecord) in `src/core/models.py`

---

## Phase 2: Core Services Foundation

### Summary
Establish authentication, artifact storage, configuration management, and audit logging that all services depend on.

**Test Criteria**: Services can authenticate, store/retrieve artifacts, log operations; no hardcoded credentials.

---

- [X] **T004** Create request/response schemas matching OpenAPI contract in `src/core/schemas.py` using Pydantic

- [X] **T005** [P] Implement artifact storage abstraction (interface + Azure Blob implementation) in `src/artifacts/store.py` with versioning and metadata

- [X] **T006** [P] Implement structured audit logging and telemetry service in `src/core/audit.py` (operations log, deployments log, approval records)

- [X] **T007** Implement Azure authentication (managed identity + service principal) and Key Vault secret retrieval in `src/core/auth.py`

---

## Phase 3: User Story 1 (P1) - Auto-design Model Draft

### Summary
**User Story Goal**: Data Engineer submits schema → Agent produces draft semantic model with fact/dimension roles, relationships, and measure candidates.

**Independent Test**:  
Given a CSV schema with two tables (orders, customers) linked by FK, assert:
1. Modeler identifies `orders` as fact, `customers` as dimension
2. Relationship inferred: `orders.customer_id` → `customers.customer_id` (One-to-Many)
3. Measures generated: SUM(amount), COUNT(order_id), AVG(amount)
4. Each inference includes confidence score and rule ID

**Acceptance**: Modeler achieves ≥90% accuracy on 10 benchmark datasets

---

- [X] **T008** [US1] Create Modeler service skeleton in `src/modeler/service.py` with `infer_model(schema: SourceSchema) → SemanticModel` interface

- [X] **T009** [P] [US1] Implement fact/dimension inference heuristics in `src/modeler/inference.py`:
  - Row count heuristics (dimensions < 1M rows typical; facts often larger)
  - Column type distribution (dimensions: high % strings; facts: high % numeric/datetime)
  - Naming patterns (dim_*, fact_*, etc.)

- [X] **T010** [P] [US1] Implement relationship detection in `src/modeler/relationships.py`:
  - FK/PK pattern matching via column naming (e.g., *_id matches PK)
  - Cardinality inference from distinct count profiles
  - Circular relationship flagging (for validator to handle)

- [X] **T011** [P] [US1] Implement measure candidate generation in `src/modeler/measures.py`:
  - Auto-generate SUM, AVG, COUNT, MIN, MAX, DISTINCT COUNT for numeric/datetime columns
  - Mark generated vs. custom measures
  - Assign measure containers to fact tables

- [X] **T012** [US1] Implement inference traceability in `src/modeler/trace.py`:
  - Create InferenceTrace objects for each decision (ruleId, confidence, explanation)
  - Attach traces to inferred relationships, measures, and semantic types

- [X] **T013** [US1] Write unit tests for modeler service in `tests/unit/test_modeler.py`:
  - Test fact/dimension inference on synthetic schemas
  - Test relationship detection (FK matching, cardinality)
  - Test measure generation for different column types
  - Achieve ≥70% code coverage

- [X] **T014** [US1] Implement CLI command in `src/agent/runner.py`:
  ```bash
  python -m src.agent.runner infer --schema <path> --output <path> [--hierarchy-strategy standard]
  ```

- [X] **T015** [US1] Implement OpenAPI route in `src/main.py`:
  ```
  POST /models
  Request: { schemaId, modelName?, hierarchyStrategy? }
  Response: SemanticModel (with status: Draft)
  ```

---

## Phase 4: User Story 2 (P1) - Validate & Flag Anti-patterns

### Summary
**User Story Goal**: Data Engineer runs validation on a model → Agent flags anti-patterns and governance issues with remediation.

**Independent Test**:  
Given a model with intentional anti-patterns:
1. Circular relationships detected and flagged
2. High-cardinality join keys (>1M distinct) warned
3. Wide tables (>200 columns) noted with column pruning suggestions
4. PII columns flagged if not masked
5. Validation report includes severity (Critical/High/Medium/Low) and remediation

**Acceptance**: Validator flags ≥95% of seeded anti-patterns; false positive rate <5%

---

- [X] **T016** [US2] Create Validator service skeleton in `src/validator/service.py` with `validate_model(model: SemanticModel) → ValidationReport` interface

- [X] **T017** [P] [US2] Implement circular relationship detection in `src/validator/checks.py`:
  - Graph traversal to detect cycles
  - Recommend removing or denormalizing one relationship

- [X] **T018** [P] [US2] Implement cardinality and join key validation in `src/validator/checks.py`:
  - High-cardinality key detection (>1M distinct values)
  - Check join keys exist in both tables
  - Warn on grain mismatches (many-to-many risks)

- [X] **T019** [P] [US2] Implement performance heuristics in `src/validator/checks.py`:
  - Wide table detection (>200 columns)
  - Expensive calculated columns (row-level aggregations)
  - Complexity scoring (memory usage estimate)

- [X] **T020** [P] [US2] Implement governance rules in `src/validator/governance.py`:
  - Data classification validation (PII, Confidential, etc.)
  - Enforce masking rules per policy
  - Check for required annotations (description, owner, SLA)

- [X] **T021** [US2] Implement validation report generation in `src/validator/report.py`:
  - Aggregate issues by severity and category
  - Include remediation suggestions for each issue
  - Format as JSON with human summary

- [X] **T022** [US2] Write unit tests for validator service in `tests/unit/test_validator.py`:
  - Test circular relationship detection
  - Test cardinality warnings (mock high-cardinality columns)
  - Test PII flagging
  - Test wide table detection
  - Achieve ≥70% code coverage

- [X] **T023** [US2] Implement CLI command in `src/agent/runner.py`:
  ```bash
  python -m src.agent.runner validate --model <path> --output <path> [--strict true|false]
  ```

- [X] **T024** [US2] Implement OpenAPI route in `src/main.py`:
  ```
  POST /models/{modelId}/validate
  Response: ValidationReport (overallStatus, issues[], recommendations[])
  ```

---

## Phase 5: User Story 3 (P2) - Optimize & Direct Lake

### Summary
**User Story Goal**: Data Engineer runs optimization → Agent recommends and applies Direct Lake optimizations (column pruning, aggregations, partitioning).

**Independent Test**:  
Given a wide fact table (500 columns, 1B+ rows) with high-cardinality timestamp:
1. Column pruning recommendations generated (remove nullable string columns with >50% nulls)
2. Aggregation strategy suggested (pre-aggregate daily by region)
3. Direct Lake partitioning hints provided (partition by date)

**Acceptance**: Optimizer provides measurable recommendations; query latency improvements validated in staging

---

- [ ] **T025** [US3] Create Optimizer service skeleton in `src/optimizer/service.py` with `optimize_model(model: SemanticModel, strategy: str) → SemanticModel` interface

- [ ] **T026** [P] [US3] Implement column pruning recommendations in `src/optimizer/pruning.py`:
  - Remove high-null columns (>70% nulls)
  - Remove redundant columns (high correlation with other columns)
  - Prioritize columns used in relationships and measures

- [ ] **T027** [P] [US3] Implement aggregation strategies in `src/optimizer/aggregation.py`:
  - Detect common drill-down patterns (date, region, product)
  - Suggest pre-aggregated fact tables for performance
  - Recommend conformed dimensions

- [ ] **T028** [P] [US3] Implement Direct Lake optimization in `src/optimizer/direct_lake.py`:
  - Column type mapping for Direct Lake compatibility
  - Partitioning strategy (by date, by region, by grain)
  - Time-bucketing suggestions for high-cardinality timestamps

- [ ] **T029** [US3] Implement optimization report generation in `src/optimizer/report.py`:
  - Summarize recommendations by category (pruning, aggregation, partitioning)
  - Estimate query latency improvements
  - Provide implementation priority

- [ ] **T030** [US3] Write unit tests for optimizer service in `tests/unit/test_optimizer.py`:
  - Test column pruning logic
  - Test aggregation suggestions
  - Test Direct Lake hints
  - Achieve ≥60% code coverage

- [ ] **T031** [US3] Implement CLI command in `src/agent/runner.py`:
  ```bash
  python -m src.agent.runner optimize --model <path> --strategy [minimal|standard|aggressive] --target [DirectLake|Lakehouse] --output <path>
  ```

- [ ] **T032** [US3] Implement OpenAPI route in `src/main.py`:
  ```
  POST /models/{modelId}/optimize
  Request: { strategy, targetPlatform }
  Response: SemanticModel (with optimizations[] and status: Optimized)
  ```

---

## Phase 6: User Story 4 (P1) - Deployment & Approval

### Summary
**User Story Goal**: BI Analyst initiates deployment with approval gate → Agent creates artifacts, performs dry-run, and deploys on approval.

**Independent Test**:  
1. Dry-run mode: TMSL/TMDL generated, pre-deploy validations pass, Fabric not modified ✅
2. Approval workflow: GitHub PR labeled `approve-deploy`, reviewer approves, agent detects and deploys
3. Deployment report generated with status, artifact paths, and post-deploy health checks
4. Rollback plan emitted on failure (no auto-rollback in MVP)

**Acceptance**: Dry-run succeeds 100%; staging `apply` succeeds ≥95%; production requires approval

---

- [ ] **T033** [US4] Create Deployer service skeleton in `src/deployer/service.py` with `deploy_to_fabric(model: SemanticModel, workspace_id: str, mode: str) → DeploymentJob` interface

- [ ] **T034** [P] [US4] Implement TMSL/TMDL artifact generation in `src/deployer/artifacts.py`:
  - Convert SemanticModel → TMSL (via json template or direct generation)
  - Export TMDL if Fabric SDK supports
  - Include metadata JSON (measures, relationships, hierarchies)

- [ ] **T035** [P] [US4] Implement Fabric API client wrapper in `src/deployer/fabric_client.py`:
  - REST client for Power BI / Fabric APIs
  - Import TMSL/TMDL to workspace
  - Query deployment status and diagnostics
  - Handle 429 throttling and retries

- [ ] **T036** [US4] Implement GitHub PR approval detection in `src/deployer/approval.py`:
  - Detect PR label `approve-deploy`
  - Query GitHub API for merger and timestamp
  - Create ApprovalRecord with approver details and PR URL

- [ ] **T037** [US4] Implement deployment job orchestration in `src/deployer/orchestrator.py`:
  - DryRun mode: generate artifacts, skip Fabric apply
  - Test mode: deploy to dev Fabric workspace
  - Apply mode: require approval, then deploy to target workspace
  - Emit rollback plan on failure

- [ ] **T038** [US4] Write unit tests for deployer service in `tests/unit/test_deployer.py`:
  - Test TMSL generation
  - Test Fabric API client (mock responses)
  - Test approval detection logic
  - Test dry-run vs. apply modes
  - Achieve ≥60% code coverage

---

## Phase 7: Integration & Polish

### Summary
Connect all services via Agent Runner, implement HTTP API and CLI entry points, run end-to-end tests, and benchmark performance.

**Test Criteria**: Full schema → validation → deployment pipeline works; 100-table schema completes in <5 min; >80% unit test coverage

---

- [ ] **T039** Implement Agent Runner in `src/agent/runner.py`:
  - Orchestrate schema ingestion → modeler → validator → optimizer → deployer
  - Handle errors and produce summary reports
  - Support all three deployment modes (dry-run, test, apply)

- [ ] **T040** [P] Implement FastAPI routes in `src/main.py`:
  - Map all OpenAPI endpoints (14 routes)
  - Add error handling (400, 403, 404, 408 responses)
  - Add request/response logging
  - Add health check endpoint (`GET /health`)

- [ ] **T041** [P] Implement CLI wrapper in `src/agent/runner.py`:
  - Typer CLI with subcommands (infer, validate, optimize, deploy)
  - Add progress indicators and rich output formatting
  - Add verbose logging option

- [ ] **T042** Write end-to-end tests in `tests/integration/test_e2e.py`:
  - Test full pipeline: schema → model → validation → optimization → deployment
  - Use sample datasets (CSV, SQL DDL)
  - Validate artifacts (TMSL, reports) are generated
  - Test approval workflow with mock GitHub API

- [ ] **T043** Benchmark performance in `tests/integration/test_performance.py`:
  - Infer model for 100-table schema; assert <5 min
  - Validate for 100-table schema; assert <2 min
  - Optimize for 100-table schema; assert <1 min
  - Generate metrics report (latency by phase, throughput)

---

## Parallel Execution Opportunities

**Phase 3 (US1)**: Tasks T009, T010, T011 can run in parallel (different modules).

**Phase 4 (US2)**: Tasks T017, T018, T019, T020 can run in parallel (different check types).

**Phase 5 (US3)**: Tasks T026, T027, T028 can run in parallel (different optimization strategies).

**Phase 6 (US4)**: Tasks T034, T035 can run in parallel (artifact generation and API client).

**Phase 7**: Tasks T040, T041 can run in parallel (HTTP API and CLI implementation).

**Recommended team**: 3–4 developers
- Developer 1: Phases 1–2 (setup & foundation)
- Developer 2: Phase 3 (Modeler + US1)
- Developer 3: Phase 4 (Validator + US2)
- Developer 4: Phases 5–7 (Optimizer, Deployer, Integration) [parallel start after Phase 2]

---

## Dependencies Between User Stories

```
Phase 3 (US1) → Phase 4 (US2)  [validator consumes modeler output]
Phase 4 (US2) → Phase 5 (US3)  [optimizer consumes validated model]
Phase 5 (US3) → Phase 6 (US4)  [deployer consumes optimized model]
```

**Recommendation**: Implement US1 first (achieves core modeling value), then US2 (adds quality gates), then US3 (adds performance), then US4 (adds production safety).

---

## Implementation Strategy

### MVP Scope (Week 1–2)
Complete **Phase 1 + Phase 2 + Phase 3 + Phase 4** (Modeler + Validator).
- Delivers: Schema ingestion → model inference → validation
- Enable: Data engineers can use CLI to design and validate models
- Deployment: Manual (via scripts) to staging Fabric workspace

### Phase 2 (Week 3)
Complete **Phase 5** (Optimizer).
- Delivers: Direct Lake optimization recommendations
- Enable: Models optimized for Fabric performance
- Integration: Add to pipeline, apply before deployment

### Phase 3 (Week 4+)
Complete **Phase 6 + Phase 7** (Deployer + Integration).
- Delivers: Automated deployment with GitHub approval gates
- Enable: Full end-to-end automation and audit trail
- Integration: CI/CD pipeline with approval gating

---

## Testing Strategy

### Unit Tests (Phases 3–6)
- Test each service in isolation
- Mock external dependencies (Fabric APIs, GitHub, Key Vault)
- Target: ≥70% code coverage per service

### Integration Tests (Phase 7)
- Test service interactions (modeler → validator → optimizer → deployer)
- Use sample datasets (CSV, SQL DDL)
- Mock Fabric workspace (local emulation or dev workspace)

### Contract Tests
- Validate generated TMSL against Fabric schema validator
- Validate generated measures compile correctly
- Test sample queries against generated model

### Performance Tests (Phase 7)
- Benchmark inference/validation/optimization latency
- Validate 100-table schema completes in <5 minutes

---

## Definition of Done

Each task is complete when:

1. **Code**: Implementation matches OpenAPI contract or interface definition
2. **Tests**: Unit tests pass; coverage ≥60% for that module
3. **Docs**: Docstrings added for functions; README updated if needed
4. **Review**: Code reviewed by peer; no linting errors

---

## Known Risks & Mitigations

| Risk | Mitigation |
|------|-----------|
| Fabric API changes or throttling | Use REST client abstraction; add retry-with-backoff; test against staging |
| Circular relationship detection false positives | Implement conservative detection; require manual validation |
| Performance targets not met on large schemas | Use sampling for initial inference; optimize hot paths; benchmark early |
| GitHub approval workflow complexity | Start with simple label detection; extend later |
| Data classification handling gaps | Document which fields require masking; validate in tests |

---

## Next Steps

**Recommended**: Run `/doit.implementit` to begin execution of tasks in order.

**Alternative**: Start with T001–T007 (setup & foundation) in parallel, then begin US1 (T008–T015).

---

## References

- **Specification**: [spec.md](../specs/001-semantic-model-agent/spec.md)
- **Implementation Plan**: [plan.md](../specs/001-semantic-model-agent/plan.md)
- **Data Model**: [data-model.md](../specs/001-semantic-model-agent/data-model.md)
- **OpenAPI Contract**: [contracts/openapi.yaml](../specs/001-semantic-model-agent/contracts/openapi.yaml)
- **Quickstart**: [quickstart.md](../specs/001-semantic-model-agent/quickstart.md)
- **Constitution**: [.doit/memory/constitution.md](./.doit/memory/constitution.md)

---

**Total Estimated Effort**: 19 days (3–4 weeks with 3–4 developers and parallelization)
