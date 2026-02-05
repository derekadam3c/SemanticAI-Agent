"""Artifact storage abstraction and Azure Blob implementation"""
from abc import ABC, abstractmethod
from typing import Optional, Dict, Any, List
from datetime import datetime
import json
from pathlib import Path
import hashlib

from src.core.logging import get_logger
from src.core.models import SemanticModel, SourceSchema, ValidationReport, DeploymentJob

logger = get_logger(__name__)


class ArtifactStore(ABC):
    """Abstract base class for artifact storage"""

    @abstractmethod
    def save_artifact(
        self,
        artifact_type: str,
        artifact_id: str,
        data: Any,
        metadata: Optional[Dict[str, Any]] = None,
        version: Optional[str] = None
    ) -> str:
        """
        Save an artifact to storage.
        
        Args:
            artifact_type: Type of artifact (schema, model, report, deployment)
            artifact_id: Unique identifier for the artifact
            data: Artifact data (dict, Pydantic model, or JSON string)
            metadata: Optional metadata to store with the artifact
            version: Optional version string (defaults to timestamp-based)
            
        Returns:
            Storage path or URI of the saved artifact
        """
        pass

    @abstractmethod
    def load_artifact(
        self,
        artifact_type: str,
        artifact_id: str,
        version: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Load an artifact from storage.
        
        Args:
            artifact_type: Type of artifact
            artifact_id: Unique identifier
            version: Optional specific version (defaults to latest)
            
        Returns:
            Artifact data as dictionary, or None if not found
        """
        pass

    @abstractmethod
    def list_artifacts(
        self,
        artifact_type: str,
        limit: int = 100,
        offset: int = 0
    ) -> List[Dict[str, Any]]:
        """
        List artifacts of a given type.
        
        Args:
            artifact_type: Type of artifact
            limit: Maximum number of results
            offset: Offset for pagination
            
        Returns:
            List of artifact metadata dictionaries
        """
        pass

    @abstractmethod
    def delete_artifact(
        self,
        artifact_type: str,
        artifact_id: str,
        version: Optional[str] = None
    ) -> bool:
        """"
        Delete an artifact from storage.
        
        Args:
            artifact_type: Type of artifact
            artifact_id: Unique identifier
            version: Optional specific version (defaults to all versions)
            
        Returns:
            True if deleted successfully, False otherwise
        """
        pass


class LocalFileArtifactStore(ArtifactStore):
    """Local filesystem-based artifact storage (for development/testing)"""

    def __init__(self, base_path: str = "./artifacts"):
        self.base_path = Path(base_path)
        self.base_path.mkdir(parents=True, exist_ok=True)
        logger.info("Initialized LocalFileArtifactStore", base_path=str(self.base_path))

    def _get_artifact_path(self, artifact_type: str, artifact_id: str, version: Optional[str] = None) -> Path:
        """Get the file path for an artifact"""
        type_dir = self.base_path / artifact_type
        type_dir.mkdir(exist_ok=True)
        
        if version:
            filename = f"{artifact_id}_{version}.json"
        else:
            filename = f"{artifact_id}_latest.json"
        
        return type_dir / filename

    def _serialize_artifact(self, data: Any) -> str:
        """Serialize artifact data to JSON string"""
        if hasattr(data, 'model_dump'):
            # Pydantic model
            return json.dumps(data.model_dump(), indent=2, default=str)
        elif isinstance(data, dict):
            return json.dumps(data, indent=2, default=str)
        elif isinstance(data, str):
            return data
        else:
            raise ValueError(f"Unsupported data type for artifact: {type(data)}")

    def save_artifact(
        self,
        artifact_type: str,
        artifact_id: str,
        data: Any,
        metadata: Optional[Dict[str, Any]] = None,
        version: Optional[str] = None
    ) -> str:
        """Save artifact to local filesystem"""
        if not version:
            version = datetime.now().strftime("%Y%m%d_%H%M%S")

        artifact_path = self._get_artifact_path(artifact_type, artifact_id, version)
        latest_path = self._get_artifact_path(artifact_type, artifact_id, None)

        # Prepare artifact envelope with metadata
        artifact_envelope = {
            "artifact_type": artifact_type,
            "artifact_id": artifact_id,
            "version": version,
            "created_at": datetime.now().isoformat(),
            "metadata": metadata or {},
            "data": json.loads(self._serialize_artifact(data)) if isinstance(self._serialize_artifact(data), str) else data
        }

        # Write versioned file
        with open(artifact_path, 'w', encoding='utf-8') as f:
            json.dump(artifact_envelope, f, indent=2, default=str)

        # Update latest symlink/copy
        with open(latest_path, 'w', encoding='utf-8') as f:
            json.dump(artifact_envelope, f, indent=2, default=str)

        logger.info(
            "Artifact saved",
            artifact_type=artifact_type,
            artifact_id=artifact_id,
            version=version,
            path=str(artifact_path)
        )

        return str(artifact_path)

    def load_artifact(
        self,
        artifact_type: str,
        artifact_id: str,
        version: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """Load artifact from local filesystem"""
        artifact_path = self._get_artifact_path(artifact_type, artifact_id, version)

        if not artifact_path.exists():
            logger.warning(
                "Artifact not found",
                artifact_type=artifact_type,
                artifact_id=artifact_id,
                version=version
            )
            return None

        with open(artifact_path, 'r', encoding='utf-8') as f:
            artifact_envelope = json.load(f)

        logger.info(
            "Artifact loaded",
            artifact_type=artifact_type,
            artifact_id=artifact_id,
            version=artifact_envelope.get("version")
        )

        return artifact_envelope

    def list_artifacts(
        self,
        artifact_type: str,
        limit: int = 100,
        offset: int = 0
    ) -> List[Dict[str, Any]]:
        """List artifacts from local filesystem"""
        type_dir = self.base_path / artifact_type

        if not type_dir.exists():
            return []

        artifacts = []
        for file_path in sorted(type_dir.glob("*_latest.json")):
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    envelope = json.load(f)
                    artifacts.append({
                        "id": envelope.get("artifact_id"),
                        "version": envelope.get("version"),
                        "created_at": envelope.get("created_at"),
                        "metadata": envelope.get("metadata", {})
                    })
            except Exception as e:
                logger.error("Failed to read artifact", file=str(file_path), error=str(e))

        # Apply pagination
        return artifacts[offset:offset + limit]

    def delete_artifact(
        self,
        artifact_type: str,
        artifact_id: str,
        version: Optional[str] = None
    ) -> bool:
        """Delete artifact from local filesystem"""
        if version:
            artifact_path = self._get_artifact_path(artifact_type, artifact_id, version)
            if artifact_path.exists():
                artifact_path.unlink()
                logger.info("Artifact deleted", path=str(artifact_path))
                return True
        else:
            # Delete all versions
            type_dir = self.base_path / artifact_type
            deleted = False
            for file_path in type_dir.glob(f"{artifact_id}_*.json"):
                file_path.unlink()
                deleted = True
                logger.info("Artifact version deleted", path=str(file_path))
            return deleted

        return False


class AzureBlobArtifactStore(ArtifactStore):
    """Azure Blob Storage-based artifact storage (for production)"""

    def __init__(self, connection_string: str, container_name: str = "artifacts"):
        """
        Initialize Azure Blob artifact store.
        
        Args:
            connection_string: Azure Storage connection string
            container_name: Blob container name
        """
        # TODO: Implement Azure Blob Storage integration
        # from azure.storage.blob import BlobServiceClient
        # self.blob_service_client = BlobServiceClient.from_connection_string(connection_string)
        # self.container_name = container_name
        # self.container_client = self.blob_service_client.get_container_client(container_name)
        
        logger.warning("AzureBlobArtifactStore not yet implemented, using LocalFileArtifactStore as fallback")
        self._fallback = LocalFileArtifactStore()

    def save_artifact(self, artifact_type: str, artifact_id: str, data: Any, metadata: Optional[Dict[str, Any]] = None, version: Optional[str] = None) -> str:
        # TODO: Implement Azure Blob save
        return self._fallback.save_artifact(artifact_type, artifact_id, data, metadata, version)

    def load_artifact(self, artifact_type: str, artifact_id: str, version: Optional[str] = None) -> Optional[Dict[str, Any]]:
        # TODO: Implement Azure Blob load
        return self._fallback.load_artifact(artifact_type, artifact_id, version)

    def list_artifacts(self, artifact_type: str, limit: int = 100, offset: int = 0) -> List[Dict[str, Any]]:
        # TODO: Implement Azure Blob list
        return self._fallback.list_artifacts(artifact_type, limit, offset)

    def delete_artifact(self, artifact_type: str, artifact_id: str, version: Optional[str] = None) -> bool:
        # TODO: Implement Azure Blob delete
        return self._fallback.delete_artifact(artifact_type, artifact_id, version)


# Legacy helper function (kept for backward compatibility)
def write_artifact(obj: dict, path: Path) -> Path:
    """
    Legacy helper function for writing artifacts.
    Consider using LocalFileArtifactStore instead.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2))
    return path

