"""Azure authentication and Key Vault secret retrieval"""
from typing import Optional, Dict, Any
from azure.identity import DefaultAzureCredential, ClientSecretCredential, ManagedIdentityCredential
from azure.keyvault.secrets import SecretClient
import os

from src.core.logging import get_logger

logger = get_logger(__name__)


class AzureAuthManager:
    """Manages Azure authentication using managed identity or service principal"""

    def __init__(
        self,
        tenant_id: Optional[str] = None,
        client_id: Optional[str] = None,
        client_secret: Optional[str] = None,
        use_managed_identity: bool = True
    ):
        """
        Initialize Azure authentication manager.
        
        Args:
            tenant_id: Azure AD tenant ID (for service principal auth)
            client_id: Application/client ID (for service principal or managed identity)
            client_secret: Client secret (for service principal auth)
            use_managed_identity: If True, use managed identity; otherwise use service principal
        """
        self.tenant_id = tenant_id or os.getenv("AZURE_TENANT_ID")
        self.client_id = client_id or os.getenv("AZURE_CLIENT_ID")
        self.client_secret = client_secret or os.getenv("AZURE_CLIENT_SECRET")
        self.use_managed_identity = use_managed_identity

        self._credential = None
        logger.info(
            "Initialized AzureAuthManager",
            use_managed_identity=use_managed_identity,
            has_client_id=bool(self.client_id)
        )

    def get_credential(self):
        """
        Get Azure credential for authentication.
        
        Returns:
            Azure credential object (DefaultAzureCredential, ManagedIdentityCredential, or ClientSecretCredential)
        """
        if self._credential is not None:
            return self._credential

        if self.use_managed_identity:
            if self.client_id:
                # User-assigned managed identity
                self._credential = ManagedIdentityCredential(client_id=self.client_id)
                logger.info("Using user-assigned managed identity", client_id=self.client_id)
            else:
                # System-assigned managed identity or default credential chain
                self._credential = DefaultAzureCredential()
                logger.info("Using DefaultAzureCredential (managed identity or Azure CLI)")
        else:
            # Service principal authentication
            if not all([self.tenant_id, self.client_id, self.client_secret]):
                raise ValueError(
                    "Service principal authentication requires tenant_id, client_id, and client_secret"
                )
            self._credential = ClientSecretCredential(
                tenant_id=self.tenant_id,
                client_id=self.client_id,
                client_secret=self.client_secret
            )
            logger.info("Using service principal authentication", tenant_id=self.tenant_id)

        return self._credential

    def get_access_token(self, scope: str = "https://management.azure.com/.default") -> str:
        """
        Get an access token for the specified scope.
        
        Args:
            scope: OAuth scope for the token
            
        Returns:
            Access token string
        """
        credential = self.get_credential()
        token = credential.get_token(scope)
        logger.debug("Acquired access token", scope=scope)
        return token.token


class KeyVaultManager:
    """Manages Azure Key Vault secret retrieval"""

    def __init__(self, vault_url: str, credential=None):
        """
        Initialize Key Vault manager.
        
        Args:
            vault_url: Azure Key Vault URL (e.g., https://myvault.vault.azure.net/)
            credential: Azure credential object (if None, uses DefaultAzureCredential)
        """
        self.vault_url = vault_url
        self.credential = credential or DefaultAzureCredential()
        self.secret_client = SecretClient(vault_url=vault_url, credential=self.credential)
        logger.info("Initialized KeyVaultManager", vault_url=vault_url)

    def get_secret(self, secret_name: str) -> str:
        """
        Retrieve a secret from Key Vault.
        
        Args:
            secret_name: Name of the secret to retrieve
            
        Returns:
            Secret value as string
        """
        try:
            secret = self.secret_client.get_secret(secret_name)
            logger.info("Retrieved secret from Key Vault", secret_name=secret_name)
            return secret.value
        except Exception as e:
            logger.error("Failed to retrieve secret from Key Vault", secret_name=secret_name, error=str(e))
            raise

    def set_secret(self, secret_name: str, secret_value: str) -> None:
        """
        Store a secret in Key Vault.
        
        Args:
            secret_name: Name of the secret
            secret_value: Value to store
        """
        try:
            self.secret_client.set_secret(secret_name, secret_value)
            logger.info("Stored secret in Key Vault", secret_name=secret_name)
        except Exception as e:
            logger.error("Failed to store secret in Key Vault", secret_name=secret_name, error=str(e))
            raise

    def delete_secret(self, secret_name: str) -> None:
        """
        Delete a secret from Key Vault.
        
        Args:
            secret_name: Name of the secret to delete
        """
        try:
            poller = self.secret_client.begin_delete_secret(secret_name)
            poller.wait()
            logger.info("Deleted secret from Key Vault", secret_name=secret_name)
        except Exception as e:
            logger.error("Failed to delete secret from Key Vault", secret_name=secret_name, error=str(e))
            raise

    def list_secrets(self) -> list:
        """
        List all secret names in Key Vault.
        
        Returns:
            List of secret names
        """
        try:
            secrets = list(self.secret_client.list_properties_of_secrets())
            secret_names = [s.name for s in secrets]
            logger.info("Listed secrets from Key Vault", count=len(secret_names))
            return secret_names
        except Exception as e:
            logger.error("Failed to list secrets from Key Vault", error=str(e))
            raise


# Global auth manager instance
_auth_manager: Optional[AzureAuthManager] = None
_keyvault_manager: Optional[KeyVaultManager] = None


def get_auth_manager(
    tenant_id: Optional[str] = None,
    client_id: Optional[str] = None,
    client_secret: Optional[str] = None,
    use_managed_identity: bool = True
) -> AzureAuthManager:
    """
    Get or create the global Azure auth manager instance.
    
    Args:
        tenant_id: Azure AD tenant ID (only used on first call)
        client_id: Application/client ID (only used on first call)
        client_secret: Client secret (only used on first call)
        use_managed_identity: Use managed identity if True (only used on first call)
        
    Returns:
        AzureAuthManager instance
    """
    global _auth_manager
    if _auth_manager is None:
        _auth_manager = AzureAuthManager(
            tenant_id=tenant_id,
            client_id=client_id,
            client_secret=client_secret,
            use_managed_identity=use_managed_identity
        )
    return _auth_manager


def get_keyvault_manager(vault_url: Optional[str] = None, credential=None) -> KeyVaultManager:
    """
    Get or create the global Key Vault manager instance.
    
    Args:
        vault_url: Azure Key Vault URL (only used on first call, or from env AZURE_KEYVAULT_URL)
        credential: Azure credential (optional, uses default if not provided)
        
    Returns:
        KeyVaultManager instance
    """
    global _keyvault_manager
    if _keyvault_manager is None:
        vault_url = vault_url or os.getenv("AZURE_KEYVAULT_URL")
        if not vault_url:
            raise ValueError("vault_url or AZURE_KEYVAULT_URL environment variable is required")
        _keyvault_manager = KeyVaultManager(vault_url=vault_url, credential=credential)
    return _keyvault_manager
