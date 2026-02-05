"""FastAPI HTTP entrypoint for the Semantic Modeling Agent"""
from fastapi import FastAPI, HTTPException, status
from fastapi.responses import JSONResponse
from typing import Optional
import uuid
from datetime import datetime

from src.core.logging import configure_logging, get_logger
from src.core.schemas import (
    SchemaIngestRequest,
    SchemaIngestResponse,
    ModelInferenceRequest,
    ErrorResponse,
    HealthResponse
)
from src.core.models import SourceSchema, SemanticModel
from src.modeler.service import ModelerService
from src.artifacts.store import LocalFileArtifactStore
from src.core.audit import get_audit_service

# Configure logging
configure_logging(log_level="INFO", json_format=False)
logger = get_logger(__name__)

app = FastAPI(
    title="Fabric Semantic Modeling Agent",
    version="1.0.0",
    description="AI-powered semantic model inference, validation, and deployment for Microsoft Fabric"
)

# Initialize services
artifact_store = LocalFileArtifactStore()
modeler_service = ModelerService()
audit_service = get_audit_service()


@app.get("/health", response_model=HealthResponse)
def health():
    """Health check endpoint"""
    return HealthResponse(
        status="healthy",
        version="1.0.0",
        timestamp=datetime.now(),
        dependencies={
            "artifact_store": "ok",
            "modeler_service": "ok"
        }
    )


@app.post("/schemas", response_model=SchemaIngestResponse, status_code=status.HTTP_201_CREATED)
def ingest_schema(request: SchemaIngestRequest):
    """
    Ingest a dataset schema for processing.
    
    Stores the schema in the artifact store and returns a schema ID.
    """
    try:
        # Create SourceSchema from request
        schema = SourceSchema(
            name=request.name,
            source_type=request.source_type,
            tables=request.source_tables
        )
        
        # Generate schema ID
        schema_id = str(uuid.uuid4())
        schema.metadata = {"id": schema_id}

        # Save to artifact store
        artifact_store.save_artifact(
            artifact_type="schema",
            artifact_id=schema_id,
            data=schema
        )

        # Log audit event
        audit_service.log_schema_ingestion(
            schema_id=schema_id,
            schema_name=schema.name,
            source_type=schema.source_type.value,
            table_count=len(schema.tables)
        )

        logger.info("Schema ingested", schema_id=schema_id, name=schema.name)

        return SchemaIngestResponse(
            schema_id=schema_id,
            name=schema.name,
            source_type=schema.source_type,
            ingestion_date=datetime.now(),
            table_count=len(schema.tables)
        )

    except Exception as e:
        logger.error("Schema ingestion failed", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Schema ingestion failed: {str(e)}"
        )


@app.post("/models", response_model=SemanticModel, status_code=status.HTTP_201_CREATED)
def infer_model(request: ModelInferenceRequest):
    """
    Infer a semantic model from a schema.
    
    Analyzes the schema and generates a draft semantic model with:
    - Fact/dimension classification
    - Inferred relationships
    - Candidate measures
    """
    try:
        # Load schema from artifact store
        schema_artifact = artifact_store.load_artifact(
            artifact_type="schema",
            artifact_id=request.schema_id
        )

        if not schema_artifact:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Schema not found: {request.schema_id}"
            )

        # Parse schema
        schema = SourceSchema(**schema_artifact["data"])

        # Infer model
        model = modeler_service.infer_model(
            schema=schema,
            model_name=request.model_name,
            hierarchy_strategy=request.hierarchy_strategy
        )

        # Save model to artifact store
        artifact_store.save_artifact(
            artifact_type="model",
            artifact_id=model.id,
            data=model,
            metadata={"source_schema_id": request.schema_id}
        )

        # Log audit event
        audit_service.log_model_inference(
            model_id=model.id,
            schema_id=request.schema_id,
            table_count=len(model.tables),
            relationship_count=len(model.relationships),
            measure_count=len(model.measures)
        )

        logger.info(
            "Model inferred",
            model_id=model.id,
            schema_id=request.schema_id,
            tables=len(model.tables),
            relationships=len(model.relationships),
            measures=len(model.measures)
        )

        return model

    except HTTPException:
        raise
    except Exception as e:
        logger.error("Model inference failed", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Model inference failed: {str(e)}"
        )


@app.get("/models/{model_id}", response_model=SemanticModel)
def get_model(model_id: str):
    """Retrieve a semantic model by ID"""
    try:
        model_artifact = artifact_store.load_artifact(
            artifact_type="model",
            artifact_id=model_id
        )

        if not model_artifact:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Model not found: {model_id}"
            )

        model = SemanticModel(**model_artifact["data"])
        return model

    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to retrieve model", model_id=model_id, error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve model: {str(e)}"
        )


# Placeholder routes for future phases
@app.post("/models/{model_id}/validate")
def validate_model(model_id: str, strict: bool = False):
    """
    Validate a semantic model and generate a validation report.
    
    Checks for anti-patterns, governance issues, and performance problems.
    """
    try:
        from src.validator.service import ValidatorService
        
        # Load model from artifact store
        model_artifact = artifact_store.load_artifact(
            artifact_type="model",
            artifact_id=model_id
        )

        if not model_artifact:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Model not found: {model_id}"
            )

        # Parse model
        model = SemanticModel(**model_artifact["data"])

        # Validate model
        validator_service = ValidatorService()
        report = validator_service.validate_model(model=model, strict=strict)

        # Save validation report
        artifact_store.save_artifact(
            artifact_type="validation_report",
            artifact_id=report.id,
            data=report,
            metadata={"model_id": model_id}
        )

        # Log audit event
        audit_service.log_validation(
            model_id=model_id,
            issue_count=len(report.issues),
            critical_issues=report.summary.get("critical", 0) if report.summary else 0,
            overall_status=report.overall_status
        )

        logger.info(
            "Model validated",
            model_id=model_id,
            overall_status=report.overall_status,
            issue_count=len(report.issues)
        )

        return report

    except HTTPException:
        raise
    except Exception as e:
        logger.error("Validation failed", model_id=model_id, error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Validation failed: {str(e)}"
        )


@app.post("/models/{model_id}/optimize")
def optimize_model(model_id: str):
    """Optimize a semantic model (Phase 5)"""
    return {"message": "Optimization service not yet implemented", "model_id": model_id}


@app.post("/deployments")
def deploy_model():
    """Deploy a semantic model to Fabric (Phase 6)"""
    return {"message": "Deployment service not yet implemented"}

