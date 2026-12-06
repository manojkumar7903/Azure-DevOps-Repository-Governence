from fastapi import HTTPException


class AzureIntegrationError(Exception):
    pass


class AzureConfigurationError(AzureIntegrationError):
    pass


class AzureNotFoundError(AzureIntegrationError):
    pass


class AzureTimeoutError(AzureIntegrationError):
    pass


class AzureAuthenticationError(AzureIntegrationError):
    pass


class AzureForbiddenError(AzureIntegrationError):
    pass


class AzureUpstreamError(AzureIntegrationError):
    pass


def integration_http_error(exc: AzureIntegrationError) -> HTTPException:
    if isinstance(exc, AzureConfigurationError):
        return HTTPException(status_code=503, detail={"code": "not_configured", "message": str(exc)})
    if isinstance(exc, AzureNotFoundError):
        return HTTPException(status_code=404, detail=str(exc))
    if isinstance(exc, AzureTimeoutError):
        return HTTPException(status_code=502, detail="Azure DevOps integration timed out")
    if isinstance(exc, AzureAuthenticationError):
        return HTTPException(status_code=502, detail="Azure DevOps authentication failed")
    if isinstance(exc, AzureForbiddenError):
        return HTTPException(status_code=403, detail="Azure DevOps access was denied")
    return HTTPException(status_code=502, detail="Azure DevOps returned an upstream error")
