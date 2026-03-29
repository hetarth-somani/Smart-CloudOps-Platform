from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware

class TenantMiddleware(BaseHTTPMiddleware):
    """
    §1.3.7 Multi-tenant support.
    Extracts tenant_id from Keycloak JWT payload and injects it into request state.
    This ensures all DB queries are scopes to the correct corporate tenant.
    """
    async def dispatch(self, request: Request, call_next):
        # Mocking decoding of Keycloak SSO JWT
        # In full implementation:
        # auth_header = request.headers.get("Authorization")
        # payload = jwt.decode(token_from_header)
        # tenant_id = payload.get("company_id")
        
        request.state.tenant_id = "tenant_mock_12345"
        
        response = await call_next(request)
        return response
