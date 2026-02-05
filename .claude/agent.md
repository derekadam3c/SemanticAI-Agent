# Agent Context: Power BI Semantic Modeling & Deployment Agent

**Last Updated**: 2026-02-04 (Phase 1 planning)
**Status**: Active

---

## Agent Overview

The **Power BI Semantic Modeling & Deployment Agent** is an autonomous tool-enabled AI agent deployed in Azure AI Foundry and GitHub Actions. It orchestrates the design, validation, optimization, and deployment of Power BI semantic models into Microsoft Fabric workspaces.

**Primary Role**: Semantic modeling automation and governance

---

## Core Capabilities

### 1. Schema Ingestion & Analysis
- Accepts CSV, SQL, Lakehouse, Warehouse, and Tableau metadata
- Extracts table and column definitions
- Analyzes cardinality and data types
- Preserves data classification metadata

### 2. Model Inference (Modeler Service)
- Infers fact/dimension roles using pattern recognition
- Detects relationships via FK/PK matching and column naming heuristics
- Identifies candidate measures (sum, count, avg, distinct count)
- Generates explainability traces for each inference
- Supports user overrides and custom configurations

### 3. Validation (Validator Service)
- Detects anti-patterns: circular relationships, high-cardinality keys, wide tables, expensive calculated columns
- Runs cardinality and join key validation
- Enforces governance rules (PII handling, classification levels)
- Produces actionable remediation suggestions
- Supports configurable rule sets

### 4. Optimization (Optimizer Service)
- Recommends Direct Lake optimizations: column pruning, aggregation strategies
- Suggests partitioning and time-bucketing for large dimensions
- Proposes pre-aggregated fact tables for common queries
- Targets Fabric and Direct Lake performance patterns
- Configurable optimization strategies (minimal, standard, aggressive)

### 5. Deployment (Deployer Service)
- Generates TMSL and TMDL artifacts
- Supports three deployment modes: dry-run, test, apply
- Implements approval gates for production deployments via GitHub PR labels
- Performs post-deploy health checks
- Provides rollback plans and configurable auto/manual rollback

### 6. Auditing & Telemetry
- Logs all operations with structured telemetry (operationId, timestamp, status)
- Records deployment artifacts and approval records
- Provides machine-readable validation and deployment reports (JSON/YAML)
- Integrates with Azure Monitor for observability

---

## Technology Stack

**Language**: Python 3.11
**Frameworks**:
- FastAPI (HTTP API)
- Typer (CLI)
- pandas, pyarrow (data processing)
- pydantic (data validation & schemas)

**Authentication & Secrets**:
- azure-identity (managed identity / service principal)
- azure-keyvault-secrets (secure secret storage)

**Fabric & Power BI**:
- REST client wrapper for Fabric/Power BI APIs
- TMSL/TMDL generation and import
- Direct Lake schema binding

**Testing & Logging**:
- pytest (unit & integration tests)
- structlog, rich (structured logging and CLI)

**Infrastructure**:
- Docker (containerization)
- GitHub Actions (CI/CD)
- Azure Container Instances / Foundry (orchestration)

---

## Deployment Environments

### Development (Local)
- Local Python environment or Docker container
- Test Fabric workspace (read/write)
- Local artifact storage or Git-backed registry

### Staging
- Automated deployments via GitHub Actions
- Integration test Fabric workspace
- Pre-production dataset samples
- Read/write permissions for safe iteration

### Production
- Controlled deployments via GitHub PR approval workflow
- Production Fabric workspaces (write protected)
- Approval gate: PR label `approve-deploy` + reviewer sign-off
- Audit trail: GitHub merge commit SHA, approver info, timestamp
- Rollback plan emission (emit plan; default manual; configurable auto)

---

## Integration Points

### GitHub
- **Approval Workflow**: PR labels (`approve-deploy`) trigger production deployments
- **Artifact Storage**: Model artifacts and reports can be versioned in Git
- **CI/CD**: GitHub Actions workflows for schema validation, dry-run tests, and staged deployments
- **Audit Trail**: PR URLs and merge commits recorded in ApprovalRecord entities

### Azure Fabric
- **Schema Introspection**: Query Fabric Lakehouse/Warehouse metadata
- **Model Deployment**: Use Power BI / Fabric REST APIs to import TMSL/TMDL
- **Workspace Metadata**: Retrieve dataset definitions, refresh status, diagnostics
- **Direct Lake Binding**: Configure Direct Lake storage source and column mappings

### Azure Key Vault
- **Credential Storage**: Service principal credentials, Fabric workspace connection secrets
- **Secret Rotation**: Support for automatic credential rotation
- **Audit Logging**: All access logged by Azure for compliance

### Azure Monitor
- **Structured Logging**: Application Insights integration for performance tracking
- **Telemetry**: Operation counts, latencies, error rates
- **Alerting**: Deployment failures, validation timeouts, API throttling

### Azure Blob Storage
- **Artifact Versioning**: Store TMSL/TMDL, metadata, and reports
- **Long-term Retention**: Archive historical deployments and validation results
- **Artifact Recovery**: Retrieve previous versions for rollback or audit

---

## Core Workflows

### Workflow 1: Automated Schema → Model → Validation → Deployment

**Trigger**: Schema file uploaded to Git or submitted via API
**Steps**:
1. Ingest schema (SourceSchema entity created)
2. Infer model (SemanticModel created, status: Draft)
3. Validate model (ValidationReport generated)
4. Optimize model (model status: Optimized)
5. Deploy to dev Fabric workspace (dry-run or auto-apply, status: InProgress)
6. Post-deploy health checks (status: Succeeded or Failed)
7. Log artifacts and telemetry

**Output**: Deployed model or rollback plan

---

### Workflow 2: Production Deployment with Approval Gate

**Trigger**: GitHub PR labeled `approve-deploy` and merged
**Steps**:
1. Detect PR label and merge commit
2. Retrieve model and validation report from PR artifacts
3. Create ApprovalRecord (status: Approved)
4. Deploy to production Fabric workspace (mode: apply)
5. Emit rollback plan if deployment fails
6. Log approval and deployment details
7. Notify approver of result

**Output**: Production model deployed or rollback plan emitted

---

### Workflow 3: Manual Model Refinement

**Trigger**: User updates model via API or file edit
**Steps**:
1. Fetch current model (SemanticModel)
2. Apply user changes (relationships, measures, hierarchies)
3. Re-validate (ValidationReport updated)
4. User reviews issues and suggestions
5. Re-optimize if needed
6. User commits artifacts
7. Initiate deployment workflow (Workflow 1 or 2)

**Output**: Updated and tested model ready for deployment

---

## Configuration & Policies

### Model-Level Policies
- **Approval Requirement**: All production `apply` deployments require GitHub PR approval
- **Approval Roles**: Approvers must have Fabric workspace or data owner role
- **Rollback Policy**: Emit plan by default; auto-rollback configurable per workspace
- **Performance SLA**: Inference and validation ≤5 minutes for 100-table schema (MVP target)

### Data Governance Policies
- **Data Classification**: Respect PII, Confidential, Restricted, Public classifications
- **Column Masking**: Exclude or mask PII fields in exposed model layers per policy
- **Audit Trail**: All deployments logged with approver, timestamp, justification
- **Access Control**: Use managed identity and least-privilege Fabric RBAC

### Quality Gates
- **Validation Pass Required**: Deployments blocked if critical validation issues exist
- **Test Environment First**: Recommend test deployment before production apply
- **Sample Data Available**: Contract tests run on sample data when provided

---

## Known Limitations & Future Work

### Current Limitations (MVP)
1. Single workspace deployments (multi-workspace in Phase 2)
2. Auto-generated measures limited to simple aggregations (SUM, COUNT, AVG, etc.)
3. Limited custom DAX support (user can manually edit afterward)
4. Rollback defaults to manual (auto-rollback requires per-workspace config)
5. Performance targets are estimates; refinement pending benchmarking

### Planned Enhancements
- Multi-tenant and multi-workspace support
- Advanced DAX generation (time intelligence, ranking, etc.)
- Semantic model versioning and change management
- Incremental model updates (delta deployments)
- Real-time monitoring and auto-remediation
- Integration with Power BI Premium capacity planning

---

## Troubleshooting & Support

### Common Issues

**Issue**: Inference timeout on large schema
- **Solution**: Use sampling or split schema into batches
- **Example**: `--sampling-rate 0.1` for 10% sample

**Issue**: Validation flags false-positive circular relationships
- **Solution**: Review relationships and adjust cross-filter direction or remove link
- **Example**: Set `crossFilterDirection: Single` instead of `Both`

**Issue**: Deployment fails due to insufficient permissions
- **Solution**: Check Fabric workspace RBAC; ensure service principal has dataset admin or higher
- **Example**: `az fabric workspace role list --workspace-id <id>`

**Issue**: Approval gate blocks production deployment
- **Solution**: Ensure PR has label `approve-deploy` and reviewer has approver role
- **Example**: User with Fabric workspace **Data Owner** or **Admin** role

---

## References

- **Specification**: [spec.md](../../specs/001-semantic-model-agent/spec.md)
- **Architecture & Plan**: [plan.md](../../specs/001-semantic-model-agent/plan.md)
- **Data Model**: [data-model.md](../../specs/001-semantic-model-agent/data-model.md)
- **Research & Decisions**: [research.md](../../specs/001-semantic-model-agent/research.md)
- **API Contracts**: [contracts/openapi.yaml](../../specs/001-semantic-model-agent/contracts/openapi.yaml)
- **Quickstart**: [quickstart.md](../../specs/001-semantic-model-agent/quickstart.md)
- **Constitution**: [constitution.md](../../.doit/memory/constitution.md)
- **Tech Stack**: [tech-stack.md](../../.doit/memory/tech-stack.md)

---

**Agent Owner**: SemanticAI Team
**Last Reviewed**: 2026-02-04
