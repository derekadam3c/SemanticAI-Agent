"""Structured audit logging and telemetry service"""
from typing import Optional, Dict, Any
from datetime import datetime
from enum import Enum
from pathlib import Path
import json

from src.core.logging import get_logger

logger = get_logger(__name__)


class AuditEventType(str, Enum):
    """Types of audit events"""
    SCHEMA_INGESTED = "schema_ingested"
    MODEL_INFERRED = "model_inferred"
    MODEL_VALIDATED = "model_validated"
    MODEL_OPTIMIZED = "model_optimized"
    DEPLOYMENT_STARTED = "deployment_started"
    DEPLOYMENT_COMPLETED = "deployment_completed"
    DEPLOYMENT_FAILED = "deployment_failed"
    APPROVAL_GRANTED = "approval_granted"
    APPROVAL_DENIED = "approval_denied"
    ERROR = "error"
    WARNING = "warning"


class AuditService:
    """Service for logging audit events and operational telemetry"""

    def __init__(self, audit_log_path: Optional[str] = None):
        """
        Initialize audit logging service.
        
        Args:
            audit_log_path: Path to audit log file (defaults to ./logs/audit.jsonl)
        """
        self.audit_log_path = Path(audit_log_path or "./logs/audit.jsonl")
        self.audit_log_path.parent.mkdir(parents=True, exist_ok=True)
        logger.info("Initialized AuditService", log_path=str(self.audit_log_path))

    def log_event(
        self,
        event_type: AuditEventType,
        user: Optional[str] = None,
        resource_id: Optional[str] = None,
        resource_type: Optional[str] = None,
        action: Optional[str] = None,
        status: str = "success",
        details: Optional[Dict[str, Any]] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> None:
        """
        Log an audit event.
        
        Args:
            event_type: Type of event
            user: User or service principal performing the action
            resource_id: ID of resource affected
            resource_type: Type of resource (schema, model, deployment)
            action: Human-readable action description
            status: Event status (success, failure, in_progress)
            details: Additional event details
            metadata: Additional metadata
        """
        event = {
            "timestamp": datetime.now().isoformat(),
            "event_type": event_type.value,
            "user": user or "system",
            "resource_id": resource_id,
            "resource_type": resource_type,
            "action": action,
            "status": status,
            "details": details or {},
            "metadata": metadata or {}
        }

        # Write to audit log file (JSONL format)
        try:
            with open(self.audit_log_path, 'a', encoding='utf-8') as f:
                f.write(json.dumps(event, default=str) + '\n')
        except Exception as e:
            logger.error("Failed to write audit log", error=str(e))

        # Also log to structured logger
        logger.info(
            f"Audit event: {event_type.value}",
            event_type=event_type.value,
            user=user,
            resource_id=resource_id,
            status=status
        )

    def log_schema_ingestion(
        self,
        schema_id: str,
        schema_name: str,
        source_type: str,
        table_count: int,
        user: Optional[str] = None
    ) -> None:
        """Log schema ingestion event"""
        self.log_event(
            event_type=AuditEventType.SCHEMA_INGESTED,
            user=user,
            resource_id=schema_id,
            resource_type="schema",
            action=f"Ingested {source_type} schema '{schema_name}' with {table_count} tables",
            details={"schema_name": schema_name, "source_type": source_type, "table_count": table_count}
        )

    def log_model_inference(
        self,
        model_id: str,
        schema_id: str,
        table_count: int,
        relationship_count: int,
        measure_count: int,
        user: Optional[str] = None
    ) -> None:
        """Log model inference event"""
        self.log_event(
            event_type=AuditEventType.MODEL_INFERRED,
            user=user,
            resource_id=model_id,
            resource_type="model",
            action=f"Inferred model from schema {schema_id}",
            details={
                "schema_id": schema_id,
                "table_count": table_count,
                "relationship_count": relationship_count,
                "measure_count": measure_count
            }
        )

    def log_validation(
        self,
        model_id: str,
        issue_count: int,
        critical_issues: int,
        overall_status: str,
        user: Optional[str] = None
    ) -> None:
        """Log validation event"""
        self.log_event(
            event_type=AuditEventType.MODEL_VALIDATED,
            user=user,
            resource_id=model_id,
            resource_type="model",
            action=f"Validated model with {issue_count} issues",
            status=overall_status.lower(),
            details={
                "issue_count": issue_count,
                "critical_issues": critical_issues,
                "overall_status": overall_status
            }
        )

    def log_optimization(
        self,
        model_id: str,
        strategy: str,
        recommendations_count: int,
        user: Optional[str] = None
    ) -> None:
        """Log optimization event"""
        self.log_event(
            event_type=AuditEventType.MODEL_OPTIMIZED,
            user=user,
            resource_id=model_id,
            resource_type="model",
            action=f"Optimized model using {strategy} strategy",
            details={
                "strategy": strategy,
                "recommendations_count": recommendations_count
            }
        )

    def log_deployment_started(
        self,
        deployment_id: str,
        model_id: str,
        workspace_id: str,
        mode: str,
        user: Optional[str] = None
    ) -> None:
        """Log deployment start event"""
        self.log_event(
            event_type=AuditEventType.DEPLOYMENT_STARTED,
            user=user,
            resource_id=deployment_id,
            resource_type="deployment",
            action=f"Started {mode} deployment to workspace {workspace_id}",
            status="in_progress",
            details={
                "model_id": model_id,
                "workspace_id": workspace_id,
                "mode": mode
            }
        )

    def log_deployment_completed(
        self,
        deployment_id: str,
        model_id: str,
        workspace_id: str,
        mode: str,
        artifacts: list,
        user: Optional[str] = None
    ) -> None:
        """Log deployment completion event"""
        self.log_event(
            event_type=AuditEventType.DEPLOYMENT_COMPLETED,
            user=user,
            resource_id=deployment_id,
            resource_type="deployment",
            action=f"Completed {mode} deployment to workspace {workspace_id}",
            status="success",
            details={
                "model_id": model_id,
                "workspace_id": workspace_id,
                "mode": mode,
                "artifacts": artifacts
            }
        )

    def log_deployment_failed(
        self,
        deployment_id: str,
        model_id: str,
        workspace_id: str,
        error: str,
        user: Optional[str] = None
    ) -> None:
        """Log deployment failure event"""
        self.log_event(
            event_type=AuditEventType.DEPLOYMENT_FAILED,
            user=user,
            resource_id=deployment_id,
            resource_type="deployment",
            action=f"Deployment to workspace {workspace_id} failed",
            status="failure",
            details={
                "model_id": model_id,
                "workspace_id": workspace_id,
                "error": error
            }
        )

    def log_approval(
        self,
        deployment_id: str,
        approver: str,
        approved: bool,
        justification: Optional[str] = None
    ) -> None:
        """Log approval decision event"""
        event_type = AuditEventType.APPROVAL_GRANTED if approved else AuditEventType.APPROVAL_DENIED
        self.log_event(
            event_type=event_type,
            user=approver,
            resource_id=deployment_id,
            resource_type="deployment",
            action=f"Approval {'granted' if approved else 'denied'}",
            details={
                "approved": approved,
                "justification": justification
            }
        )

    def log_error(
        self,
        error_message: str,
        context: Optional[Dict[str, Any]] = None,
        user: Optional[str] = None
    ) -> None:
        """Log an error event"""
        self.log_event(
            event_type=AuditEventType.ERROR,
            user=user,
            action="Error occurred",
            status="failure",
            details={"error": error_message, "context": context or {}}
        )


# Global audit service instance
_audit_service: Optional[AuditService] = None


def get_audit_service(audit_log_path: Optional[str] = None) -> AuditService:
    """
    Get or create the global audit service instance.
    
    Args:
        audit_log_path: Path to audit log file (only used on first call)
        
    Returns:
        AuditService instance
    """
    global _audit_service
    if _audit_service is None:
        _audit_service = AuditService(audit_log_path)
    return _audit_service
