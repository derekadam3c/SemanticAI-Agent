# Data Model: Power BI Semantic Modeling & Deployment Agent

**Created**: 2026-02-04

## Key Entities

- SourceTable
  - id: string (PK)
  - name: string
  - schemaSource: enum (CSV|SQL|Lakehouse|Tableau)
  - columns: list(Column)
  - rowCount: integer
  - cardinalityProfile: object

- Column
  - name: string
  - type: string
  - sampleValues: list
  - classification: enum (Public|Confidential|Restricted|PII)

- SemanticModel
  - id: string (PK)
  - version: string
  - tables: list(ModelTable)
  - relationships: list(Relationship)
  - measures: list(Measure)
  - metadata: object

- DeploymentJob
  - id: string (PK)
  - targetWorkspace: string
  - artifacts: list(string)
  - status: enum (pending|running|succeeded|failed)
  - logs: string
  - diagnostics: object

- ValidationReport
  - id: string (PK)
  - modelId: string (FK)
  - issues: list(ValidationIssue)
  - summary: object

- ApprovalRecord
  - id: string
  - approver: string
  - timestamp: string (ISO)
  - justification: string

## ER Diagram

```mermaid
erDiagram
    SOURCETABLE ||--o{ SEMANTICMODEL : "contributes_to"
    SEMANTICMODEL ||--o{ DEPLOYMENTJOB : "deployed_by"
    SEMANTICMODEL ||--o{ VALIDATIONREPORT : "validated_by"
    DEPLOYMENTJOB ||--o{ APPROVALRECORD : "approved_by"
```
