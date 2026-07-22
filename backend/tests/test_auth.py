import pytest
from fastapi import HTTPException
from routes.auth_deps import get_current_user
import asyncio

# Mock HTTPAuthorizationCredentials
class MockCredentials:
    def __init__(self, token):
        self.credentials = token

def test_get_current_user_no_header():
    with pytest.raises(HTTPException) as excinfo:
        # Simulate no credentials passed
        asyncio.run(get_current_user(None))
    assert excinfo.value.status_code == 403 # HTTPBearer raises 403 by default if credentials missing

# Test with invalid token
def test_get_current_user_invalid_token():
    with pytest.raises(HTTPException) as excinfo:
        asyncio.run(get_current_user(MockCredentials("invalid-token")))
    assert excinfo.value.status_code == 401
