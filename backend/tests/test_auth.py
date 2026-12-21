import asyncio

import pytest
from fastapi import HTTPException

from app.deps import get_current_user


class MockCredentials:
    def __init__(self, token):
        self.credentials = token


def test_get_current_user_no_header():
    with pytest.raises((HTTPException, AttributeError)):
        asyncio.run(get_current_user(None))


def test_get_current_user_invalid_token():
    with pytest.raises(HTTPException) as excinfo:
        asyncio.run(get_current_user(MockCredentials("invalid-token")))
    assert excinfo.value.status_code == 401
