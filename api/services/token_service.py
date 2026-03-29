import jwt
from datetime import datetime, timedelta
import uuid

# In production this should be loaded from env vars
SECRET_KEY = "your-256-bit-secret"
ALGORITHM = "HS256"
DEFAULT_EXPIRY_DAYS = 7

def generate_approval_token(action_id: str, resource: str, proposed_action: str) -> dict:
    """
    Generates a signed JWT approval token.
    Returns a dict with 'token' and 'jti'.
    """
    jti = str(uuid.uuid4())
    expiration = datetime.utcnow() + timedelta(days=DEFAULT_EXPIRY_DAYS)
    
    payload = {
        "jti": jti,
        "action_id": action_id,
        "resource": resource,
        "proposed_action": proposed_action,
        "exp": expiration,
        "iat": datetime.utcnow()
    }
    
    token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
    return {
        "token": token,
        "jti": jti,
        "expires_at": expiration
    }

def validate_approval_token(token: str) -> dict:
    """
    Validates a JWT approval token.
    Raises jwt.ExpiredSignatureError or jwt.InvalidTokenError on failure.
    Returns the decoded payload.
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise ValueError("Token has expired")
    except jwt.InvalidTokenError:
        raise ValueError("Invalid token")
