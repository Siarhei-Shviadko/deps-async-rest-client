import contextvars
from typing import Any

import pytest

from async_rest_client import AbstractRestClient, DEPSTokenAuthProvider, CommonDictType, Methods

user: contextvars.ContextVar[CommonDictType] = contextvars.ContextVar("user")


@pytest.fixture
def user_context():
    yield user


@pytest.fixture
def base_test_client():
    class TestClient(AbstractRestClient):
        async def find(self, **kwargs) -> Any:
            return await self.request(method=Methods.GET, url="/api/document-type/v1/types", **kwargs)

    return TestClient


@pytest.fixture
def test_client_with_int_method():
    class TestClient(AbstractRestClient):
        async def find(self, **kwargs) -> Any:
            return await self.request(method=2, url="/api/document-type/v1/types", **kwargs)

    return TestClient


@pytest.fixture
def test_client(set_user_context):
    class TestClient(AbstractRestClient):
        def _set_authentication(self) -> None:
            self._auth_provider = DEPSTokenAuthProvider(set_user_context)

        async def find(self, **kwargs) -> Any:
            return await self.request(method=Methods.GET, url="/api/document-type/v1/types", **kwargs)

        async def create(self, **kwargs) -> Any:
            return await self.request(method=Methods.POST, url="/api/document-type/v1/types", **kwargs)

        async def save(self, **kwargs) -> Any:
            return await self.request(method=Methods.PUT, url="/api/document-type/v1/types", **kwargs)

        async def delete(self, **kwargs) -> Any:
            return await self.request(method=Methods.DELETE, url="/api/document-type/v1/types", **kwargs)

        async def update(self, **kwargs) -> Any:
            return await self.request(method=Methods.PATCH, url="/api/document-type/v1/types", **kwargs)

    return TestClient


@pytest.fixture
def deps_token():
    return {
        "subject": "some_user_id",
        "organisation": "deps-users",
        "roles": [],
        "groups": ["deps-users"],
    }


@pytest.fixture
def set_user_context(user_context, deps_token):
    token = user_context.set(deps_token)

    yield user_context

    user_context.reset(token)
