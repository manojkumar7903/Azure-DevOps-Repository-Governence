from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse


class IntegrationUnavailable(Exception):
    pass


async def integration_unavailable_handler(request: Request, exc: IntegrationUnavailable):
    return JSONResponse(status_code=502, content={"detail": "Azure DevOps integration is unavailable"})


def upstream_http_error(status_code: int, detail: str) -> HTTPException:
    if status_code == 401:
        return HTTPException(status_code=502, detail="Azure DevOps authentication failed")
    if status_code == 403:
        return HTTPException(status_code=502, detail="Azure DevOps access was denied")
    if status_code == 404:
        return HTTPException(status_code=404, detail=detail)
    return HTTPException(status_code=502, detail="Azure DevOps returned an upstream error")
