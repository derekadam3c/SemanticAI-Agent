"""Inference traceability utilities"""
from typing import Optional, Dict, Any
import uuid
from datetime import datetime

from src.core.models import InferenceTrace
from src.core.logging import get_logger

logger = get_logger(__name__)


class InferenceTracer:
    """Manages inference traceability records"""

    def __init__(self):
        self.traces = []

    def create_trace(
        self,
        rule_id: str,
        confidence: float,
        explanation: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> InferenceTrace:
        """
        Create an inference trace record.
        
        Args:
            rule_id: Identifier for the inference rule used
            confidence: Confidence score (0.0 to 1.0)
            explanation: Human-readable explanation
            metadata: Optional additional metadata
            
        Returns:
            InferenceTrace object
        """
        trace = InferenceTrace(
            rule_id=rule_id,
            confidence=confidence,
            explanation=explanation,
            metadata=metadata or {}
        )
        
        self.traces.append(trace)
        logger.debug(
            "Inference trace created",
            rule_id=rule_id,
            confidence=confidence
        )
        
        return trace

    def get_traces_by_rule(self, rule_id: str) -> list:
        """Get all traces for a specific rule"""
        return [t for t in self.traces if t.rule_id == rule_id]

    def get_low_confidence_traces(self, threshold: float = 0.7) -> list:
        """Get traces with confidence below threshold"""
        return [t for t in self.traces if t.confidence < threshold]

    def summarize(self) -> Dict[str, Any]:
        """
        Summarize all inference traces.
        
        Returns:
            Summary statistics
        """
        if not self.traces:
            return {
                "total_traces": 0,
                "average_confidence": 0.0,
                "rules_used": []
            }

        total = len(self.traces)
        avg_confidence = sum(t.confidence for t in self.traces) / total
        rules_used = list(set(t.rule_id for t in self.traces))
        low_confidence = len(self.get_low_confidence_traces())

        return {
            "total_traces": total,
            "average_confidence": round(avg_confidence, 2),
            "rules_used": rules_used,
            "low_confidence_count": low_confidence
        }

    def clear(self):
        """Clear all traces"""
        self.traces = []
        logger.debug("Inference traces cleared")
