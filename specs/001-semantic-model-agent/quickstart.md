# Quickstart: Power BI Semantic Modeling & Deployment Agent

**Last Updated**: 2026-02-04

This guide walks you through the fundamental workflow of the Power BI Semantic Modeling & Deployment Agent, from schema ingestion to model deployment.

---

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Installation](#installation)
3. [Basic Workflow](#basic-workflow)
4. [CLI Usage](#cli-usage)
5. [HTTP API Usage](#http-api-usage)
6. [Examples](#examples)
7. [Common Tasks](#common-tasks)
8. [Troubleshooting](#troubleshooting)

---

## Prerequisites

- **Python 3.11+** (or containerized environment with Docker)
- **Azure Account** with Fabric workspace access
- **Azure Credentials**: Managed identity or service principal (see [Azure Authentication](#azure-authentication))
- **Git** (optional, for PR-based approval workflows)
- **Dataset Schema**: CSV, SQL DDL, or Lakehouse/Warehouse metadata

---

## Installation

### Option 1: Local Development

Clone the repository and install dependencies:

```bash
git clone https://github.com/SemanticAI/SemanticAI-Agent.git
cd SemanticAI-Agent

# Create a virtual environment (optional but recommended)
python -m venv venv
source venv/bin/activate  # or `venv\Scripts\activate` on Windows

# Install dependencies
pip install -r requirements.txt
```

### Option 2: Docker

Build and run the agent in a container:

```bash
docker build -t semantic-agent:latest .

# Run with local schema file
docker run -v $(pwd)/schemas:/workspace/schemas \
  -e FABRIC_WORKSPACE_ID=<workspace-id> \
  -e FABRIC_AUTH_METHOD=managed-identity \
  semantic-agent:latest python -m src.agent.runner infer \
    --schema /workspace/schemas/my-schema.json
```

### Option 3: Azure Container Instances (ACI) / Foundry

Deploy the agent as a containerized service in Azure Foundry for orchestrated, scalable execution.

---

## Basic Workflow

### Phase 1: Schema Ingestion

Prepare your dataset schema as a JSON artifact:

```json
{
  "name": "retail_analytics",
  "sourceType": "CSV",
  "tables": [
    {
      "name": "fact_sales",
      "rowCount": 5000000,
      "columns": [
        {
          "name": "order_id",
          "physicalType": "INT",
          "description": "Unique order identifier",
          "classification": "Public"
        },
        {
          "name": "customer_id",
          "physicalType": "INT",
          "classification": "Confidential"
        },
        {
          "name": "sale_amount",
          "physicalType": "DECIMAL",
          "description": "Total sale amount"
        }
      ]
    },
    {
      "name": "dim_customer",
      "columns": [
        {
          "name": "customer_id",
          "physicalType": "INT"
        },
        {
          "name": "customer_name",
          "physicalType": "STRING"
        }
      ]
    }
  ]
}
```

### Phase 2: Model Inference

The agent automatically infers facts, dimensions, relationships, and measures:

```bash
python -m src.agent.runner infer \
  --schema schemas/retail_analytics.json \
  --output models/retail_draft.json
```

**Result**: A draft semantic model with:
- Identified fact tables (`fact_sales`) and dimensions (`dim_customer`)
- Inferred relationships (FK patterns: `customer_id` → `dim_customer.customer_id`)
- Candidate measures (sum, count, avg on numeric columns)

### Phase 3: Validation

Run anti-pattern checks and validation rules:

```bash
python -m src.agent.runner validate \
  --model models/retail_draft.json \
  --output reports/validation.json
```

**Result**: A validation report listing:
- Issues found (e.g., circular relationships, high-cardinality keys)
- Severity levels (critical, high, medium, low)
- Remediation suggestions

### Phase 4: Optimization

Optimize the model for Direct Lake and Fabric performance:

```bash
python -m src.agent.runner optimize \
  --model models/retail_draft.json \
  --strategy standard \
  --target DirectLake \
  --output models/retail_optimized.json
```

**Result**: An optimized model with:
- Column pruning recommendations
- Aggregation strategies
- Partitioning hints for Direct Lake

### Phase 5: Deployment

Deploy to a Fabric workspace using dry-run or apply mode:

```bash
# Dry-run: Generate artifacts without applying to Fabric
python -m src.agent.runner deploy \
  --model models/retail_optimized.json \
  --workspace-id "<fabric-workspace-id>" \
  --mode dry-run \
  --output artifacts/

# Apply: Deploy to Fabric (requires approval for production)
python -m src.agent.runner deploy \
  --model models/retail_optimized.json \
  --workspace-id "<fabric-workspace-id>" \
  --mode apply \
  --approval-pr-url "https://github.com/SemanticAI/SemanticAI-Agent/pull/123"
```

---

## CLI Usage

### Main Command

```bash
python -m src.agent.runner [COMMAND] [OPTIONS]
```

### Commands

#### `infer`
Infer a semantic model from a schema.

```bash
python -m src.agent.runner infer \
  --schema <path-to-schema-json> \
  --model-name <optional-name> \
  --output <output-file> \
  --include-calculated-columns [true|false] \
  --hierarchy-strategy [minimal|standard|comprehensive]
```

#### `validate`
Validate a semantic model.

```bash
python -m src.agent.runner validate \
  --model <path-to-model-json> \
  --output <output-file> \
  --strict [true|false]
```

#### `optimize`
Optimize a model for Direct Lake.

```bash
python -m src.agent.runner optimize \
  --model <path-to-model-json> \
  --strategy [minimal|standard|aggressive] \
  --target [DirectLake|Lakehouse|Warehouse] \
  --output <output-file>
```

#### `deploy`
Deploy a model to a Fabric workspace.

```bash
python -m src.agent.runner deploy \
  --model <path-to-model-json> \
  --workspace-id <workspace-id> \
  --mode [dry-run|test|apply] \
  --dataset-name <optional-name> \
  --approval-pr-url <optional-github-pr-url> \
  --output <output-directory>
```

---

## HTTP API Usage

### Start the API Server

```bash
python -m src.main
```

The API runs on `http://localhost:8000` by default. View API documentation at `http://localhost:8000/docs`.

### Example: Ingest a Schema

```bash
curl -X POST http://localhost:8000/schemas \
  -H "Content-Type: application/json" \
  -d @schemas/retail_analytics.json
```

**Response**:

```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "name": "retail_analytics",
  "sourceType": "CSV",
  "ingestionDate": "2026-02-04T10:30:00Z",
  "tableCount": 2
}
```

### Example: Infer a Model

```bash
curl -X POST http://localhost:8000/models \
  -H "Content-Type: application/json" \
  -d '{
    "schemaId": "550e8400-e29b-41d4-a716-446655440000",
    "modelName": "retail_semantic_model",
    "hierarchyStrategy": "standard"
  }'
```

### Example: Validate a Model

```bash
curl -X POST http://localhost:8000/models/{modelId}/validate
```

---

## Examples

### Example 1: Simple Fact-Dimension Schema

**Input Schema** (CSV with FK):

```json
{
  "name": "sales_model",
  "sourceType": "CSV",
  "tables": [
    {
      "name": "sales",
      "columns": [
        { "name": "order_date", "physicalType": "DATETIME" },
        { "name": "customer_id", "physicalType": "INT" },
        { "name": "amount", "physicalType": "DECIMAL" }
      ]
    },
    {
      "name": "customers",
      "columns": [
        { "name": "customer_id", "physicalType": "INT" },
        { "name": "name", "physicalType": "STRING" }
      ]
    }
  ]
}
```

**Expected Output**:

- `sales` identified as fact table
- `customers` identified as dimension
- Relationship: `sales.customer_id` → `customers.customer_id` (One-to-Many)
- Measures: SUM(amount), COUNT(order_id)

---

### Example 2: Multi-Grain Fact Table

Handle a fact table with mixed granularities (e.g., daily and monthly aggregates):

```json
{
  "name": "multi_grain_sales",
  "tables": [
    {
      "name": "fact_sales_daily",
      "grain": ["date", "store_id", "product_id"]
    },
    {
      "name": "fact_sales_monthly",
      "grain": ["year_month", "region"]
    }
  ]
}
```

The agent recognizes the different grains and warns about potential join issues.

---

### Example 3: Handling Missing Metadata

If sample data or descriptions are unavailable:

```json
{
  "name": "minimal_schema",
  "tables": [
    {
      "name": "unknown_table",
      "columns": [
        {
          "name": "col_1",
          "physicalType": "STRING"
        },
        {
          "name": "col_2",
          "physicalType": "DECIMAL"
        }
      ]
    }
  ]
}
```

**Agent Behavior**:
- Makes conservative inference (col_1 as dimension, col_2 as measure candidate)
- Marks fields for human review in the validation report
- Requests sample rows for refinement

---

## Common Tasks

### Task: Update a Relationship

Modify an inferred relationship if incorrect:

```bash
# Retrieve the current model
curl http://localhost:8000/models/{modelId} > current_model.json

# Edit the relationship in the JSON
# Then update
curl -X PUT http://localhost:8000/models/{modelId} \
  -H "Content-Type: application/json" \
  -d @current_model.json
```

### Task: Add Custom Measures

Extend the model with business-specific measures:

```bash
curl -X PUT http://localhost:8000/models/{modelId} \
  -H "Content-Type: application/json" \
  -d '{
    "measures": [
      {
        "name": "Total Revenue",
        "expression": "SUM([sales_amount])",
        "dataType": "Decimal",
        "formatString": "$#,##0.00"
      },
      {
        "name": "Revenue Growth %",
        "expression": "CALCULATE(SUM([sales_amount]) / PREVIOUS_QUARTER_SALES)"
      }
    ]
  }'
```

### Task: Create a Hierarchy

Add a time hierarchy for drill-down analysis:

```bash
curl -X PUT http://localhost:8000/models/{modelId} \
  -H "Content-Type: application/json" \
  -d '{
    "hierarchies": [
      {
        "name": "Date Hierarchy",
        "tableId": "{table_id}",
        "levels": [
          { "order": 1, "columnName": "year" },
          { "order": 2, "columnName": "quarter" },
          { "order": 3, "columnName": "month" },
          { "order": 4, "columnName": "date" }
        ]
      }
    ]
  }'
```

### Task: Deploy with Approval

Create a GitHub PR with the label `approve-deploy`:

1. Push model artifacts to a branch
2. Open a PR with the label `approve-deploy`
3. Request approval from a team member
4. Once merged, the agent automatically deploys:

```bash
python -m src.agent.runner deploy \
  --model models/retail_optimized.json \
  --workspace-id "<fabric-workspace-id>" \
  --mode apply \
  --approval-pr-url "https://github.com/SemanticAI/SemanticAI-Agent/pull/123"
```

---

## Azure Authentication

The agent supports multiple authentication methods:

### Managed Identity (Recommended for Fabric Workspaces)

No configuration needed; the agent automatically detects managed identity when running in Azure.

### Service Principal

Set environment variables:

```bash
export AZURE_CLIENT_ID="<app-id>"
export AZURE_CLIENT_SECRET="<secret>"
export AZURE_TENANT_ID="<tenant-id>"
```

### Interactive Login (Development)

```bash
export AZURE_AUTH_METHOD="interactive"
```

---

## Troubleshooting

### Issue: "Failed to authenticate with Fabric workspace"

**Solution**: Check Azure credentials and workspace permissions.

```bash
# Verify credentials
az account show

# Verify workspace access
az fabric workspace list
```

### Issue: "Inference timeout for large schema"

**Solution**: Use sampling or split the schema into smaller batches.

```bash
# Run with sampling for quick inference
python -m src.agent.runner infer \
  --schema schemas/large_schema.json \
  --sampling-rate 0.1  # Sample 10% of rows
```

### Issue: "Validation failed: Circular relationship detected"

**Solution**: Review the relationships and remove or denormalize as suggested.

```bash
# Check the validation report
cat reports/validation.json | grep "circular"
```

### Issue: "Deployment failed: Insufficient permissions"

**Solution**: Ensure the account has dataset admin or higher role in the workspace.

```bash
# Check workspace role
az fabric workspace role list --workspace-id <workspace-id>
```

---

## Next Steps

- Review [Data Model](data-model.md) documentation for entity schema details
- Check [Research](research.md) for design decisions and rationale
- See [Implementation Plan](plan.md) for technical architecture
- Browse [OpenAPI Contract](contracts/openapi.yaml) for full API specification
- Explore [Feature Specification](spec.md) for user stories and acceptance criteria

---

## Support

For issues, feature requests, or contributions, please open a GitHub issue or contact the SemanticAI team.
