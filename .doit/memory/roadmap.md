# Project Roadmap

**Project**: Power BI Semantic Modeling & Deployment Agent
**Last Updated**: 2026-02-04
**Managed by**: `/doit.roadmapit`

## Vision

Accelerate and standardize the creation, validation, and deployment of Power BI semantic models for Microsoft Fabric by providing an autonomous, auditable, and policy‑aware agent that converts dataset schemas into optimized, deployable semantic models, minimizes manual work, and ensures governance and performance best practices.

---

## Active Requirements

### P1 - Critical (Must Have for MVP)

- [ ] Schema ingestion and inference `[001-semantic-model-agent]`
  - **Rationale**: Core capability. Agent must accept CSV/SQL/Lakehouse/Tableau metadata and infer fact/dimension roles to produce a draft model for review.

- [ ] Validation, anti-pattern detection, and optimization `[001-semantic-model-agent]`
  - **Rationale**: Prevents poor designs reaching production; provides actionable remediation and Direct Lake guidance.

- [ ] Dry-run artifact generation and staged deployment with approval gates `[001-semantic-model-agent]`
  - **Rationale**: Enables safe testing and repeatable deployments to Fabric workspaces; production deploys require explicit approvals and audit trails.

### P2 - High Priority (Significant Business Value)

- [ ] CI integration & staging deployment automation (GitHub Actions) `[002-ci-deploy]`
  - **Rationale**: Automates dry-run in PRs and staging deploys to validate artifacts and pipelines early.

- [ ] Measure contract generation & unit/contract tests `[003-measure-contracts]`
  - **Rationale**: Ensures measures are correct and regression-safe when sample data is available.

- [ ] Direct Lake optimizations & partitioning recommendations `[004-direct-lake-opt]`
  - **Rationale**: Improve performance for large datasets and align with Fabric best practices.

### P3 - Medium Priority (Valuable)

- [ ] Multi-source reconciliation (multi-source canonicalization) `[005-multi-source]`
  - **Rationale**: Important for heterogeneous data environments but not required for initial MVP.

- [ ] Enhanced explainability and inference traceability UI/hooks `[006-explainability]`
  - **Rationale**: Boosts operator trust and speeds review by surfacing inference rules and confidence scores.

### P4 - Low Priority (Nice to Have)

- [ ] Interactive modeling UI (visual model editor) `[007-ui-editor]`
  - **Rationale**: Easier manual adjustments for analysts and data owners; can be added after core automation proves reliable.

- [ ] Advanced DAX auto-generation (complex optimizations) `[008-dax-gen]`
  - **Rationale**: Value for power-users; high complexity and edge cases—defer until model stability and testing coverage improve.

---

## Deferred Items

| Item | Original Priority | Deferred Date | Reason |
|------|-------------------|---------------|--------|
| Full automated cross-source canonicalization | P1 | 2026-02-04 | High complexity; scope deferred to P3 to deliver MVP faster |
| Full DAX auto-generation for every edge case | P2 | 2026-02-04 | High risk and testing burden; defer until robust testing corpus exists |

---

## Notes

- Follow-up actions: create feature specs for `002-ci-deploy` and `003-measure-contracts` and generate task lists via `/doit.specit` and `/doit.taskit`.
- Review P1 items after initial MVP validation and adjust priorities based on telemetry and operator feedback.
- Keep P1 limited to up to 3–5 items to ensure focus and delivery cadence.
