# Research: Power BI Semantic Modeling & Deployment Agent

**Created**: 2026-02-04
**Purpose**: Resolve Phase 0 questions and gather best practices to inform design decisions.

## Tasks

1. Fabric TMSL import patterns
   - Decision: Use direct REST import for TMSL/TMDL with polling for job status.
   - Rationale: REST import is supported and allows deterministic deployment operations and diagnostics.

2. Direct Lake optimization checklist
   - Decision: Recommend column pruning, prefer measures to calculated columns, time bucketing for high-cardinality timestamps, and pre-aggregation where needed.
   - Rationale: Aligns with Fabric guidance for Direct Lake performance.

3. Anti-pattern heuristics & scoring
   - Decision: Define a scoresheet (severity: critical/high/medium/low) with detection rules for circular relationships, high-cardinality join keys, wide tables, row-level calculations.

4. Inference traceability format
   - Decision: Produce a trace object per inference: { "ruleId": "R001", "explanation": "Detected FK pattern via column name and sample values", "confidence": 0.92 }

5. Benchmark datasets & targets
   - Action: Collect 10 representative datasets (small/medium/large) to benchmark inference time and validation accuracy.

6. Production approval & audit trail
   - Decision: Integrate with GitHub/Git flows for PR-based approval and store approval records as `ApprovalRecord` objects with approver, timestamp, and justification.

7. Measure contract generation
   - Decision: Generate simple measures (SUM/COUNT/AVG) and create contract tests using sample data. Complex DAX suggestions are recommended but not auto-generated in MVP.

8. Fabric SDK survey
   - Action: Prefer a lightweight REST client with small wrapper to avoid SDK gaps and keep dependency surface minimal. Use `azure-identity` for authentication on Azure-hosted runners.

## Deliverables

- This `research.md` (phase 0 decisions & rationale)
- A recommendation list for implementation provided as PR notes

## Phase 0 Decisions (resolved Q1–Q3)

- **Approval workflow (Q1)**: Chosen **GitHub PR approval with label**. Rationale: Integrates with Git-centric workflows and provides an auditable approval trail; simplifies enforcement via PR labels and reviewer roles.
- **Performance target (Q2)**: Chosen **≤ 5 minutes** for a 100-table schema as a balanced initial target; performance will be measured during benchmarking and refined.
- **Rollback policy (Q3)**: Chosen **Emit rollback plan and support configurable auto/manual rollback** with **default: manual rollback** for MVP; rationale: safer default while allowing automation for trusted workspaces.

**Status**: Phase 0 clarifications resolved; ready to proceed with Phase 1 design and contract generation.
