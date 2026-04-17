import json
from http import HTTPStatus

import pytest
from aioresponses import aioresponses
import asyncio
from async_rest_client import AsyncRestClientError

BASE_URL = "http://deps-document-type:8000"
ENDPOINT_URL = "/api/document-type/v1/types"


@pytest.mark.asyncio
async def test_base_client__no_errors(base_test_client):
    with aioresponses() as mocked:
        mocked.get(ENDPOINT_URL)

        client = base_test_client(base_url=BASE_URL)
        await client.find()
        await client.close()

        mocked.assert_called_with(
            ENDPOINT_URL ,
            headers={},
            trace_request_ctx={'current_attempt': 1},
        )


@pytest.mark.asyncio
async def test_client__user_context_set__user_unset__no_errors(base_test_client, user_context):
    assert user_context.get(None) is None
    with aioresponses() as mocked:
        mocked.get(ENDPOINT_URL)

        client = base_test_client(base_url=BASE_URL)
        await client.find()
        await client.close()

        mocked.assert_called_with(
            ENDPOINT_URL ,
            headers={},
            trace_request_ctx={'current_attempt': 1},
        )


@pytest.mark.asyncio
async def test_client_get__user_context_set__user_set__no_errors(test_client, deps_token):
    with aioresponses() as mocked:
        mocked.get(ENDPOINT_URL)

        client = test_client(base_url=BASE_URL)
        await client.find()
        await client.close()

        mocked.assert_called_once_with(
            ENDPOINT_URL ,
            "GET",
            headers={"deps-token": json.dumps(deps_token)},
            trace_request_ctx={"current_attempt": 1},
        )


@pytest.mark.asyncio
async def test_client_post__user_context_set__user_set__no_errors(test_client, deps_token):
    with aioresponses() as mocked:
        mocked.post(ENDPOINT_URL)

        client = test_client(base_url=BASE_URL)
        await client.create(json={})

        mocked.assert_called_once_with(
            ENDPOINT_URL ,
            "POST",
            json={},
            headers={"deps-token": json.dumps(deps_token)},
            trace_request_ctx={'current_attempt': 1},
        )


@pytest.mark.asyncio
async def test_client_put__user_context_set__user_set__no_errors(test_client, deps_token):
    with aioresponses() as mocked:
        mocked.put(ENDPOINT_URL)

        client = test_client(base_url=BASE_URL)
        await client.save(data="some_data")
        await client.close()

        mocked.assert_called_once_with(
            ENDPOINT_URL ,
            "PUT",
            data="some_data",
            headers={"deps-token": json.dumps(deps_token)},
            trace_request_ctx={'current_attempt': 1},
        )


@pytest.mark.asyncio
async def test_client_delete__user_context_set__user_set__no_errors(test_client, deps_token):
    with aioresponses() as mocked:
        mocked.delete(ENDPOINT_URL)

        client = test_client(base_url=BASE_URL)
        await client.delete()
        await client.close()

        mocked.assert_called_once_with(
            ENDPOINT_URL ,
            "DELETE",
            headers={"deps-token": json.dumps(deps_token)},
            trace_request_ctx={'current_attempt': 1},
        )


@pytest.mark.asyncio
async def test_client_patch__user_context_set__user_set__no_errors(test_client, deps_token):
    with aioresponses() as mocked:
        mocked.patch(ENDPOINT_URL)

        client = test_client(base_url=BASE_URL)
        await client.update(json=[1, 2, 3])
        await client.close()

        mocked.assert_called_once_with(
            ENDPOINT_URL ,
            "PATCH",
            json=[1, 2, 3],
            headers={"deps-token": json.dumps(deps_token)},
            trace_request_ctx={'current_attempt': 1},
        )


@pytest.mark.asyncio
async def test_client__headers_in_request__headers_unified(test_client, deps_token):
    with aioresponses() as mocked:
        mocked.get(ENDPOINT_URL)

        client = test_client(base_url=BASE_URL)
        await client.find(headers={"request_method": "some_header"})
        await client.close()

        mocked.assert_called_once_with(
            ENDPOINT_URL ,
            "GET",
            headers={"deps-token": json.dumps(deps_token), "request_method": "some_header"},
            trace_request_ctx={'current_attempt': 1},
        )


@pytest.mark.asyncio
async def test_client__int_method_in_request__error(test_client_with_int_method):
    client = test_client_with_int_method(base_url=BASE_URL)

    with pytest.raises(AsyncRestClientError) as err:
        await client.find()

    await client.close()
    assert str(err.value) == "Argument 'method' mast be <enum 'Methods'> type, <class 'int'> gotten"


@pytest.mark.asyncio
async def test_client_delete__empty_payload__valid(test_client):
    with aioresponses() as mocked:
        mocked.delete(ENDPOINT_URL, status=204, content_type='')
        client = test_client(base_url=BASE_URL)
        result = await client.delete()
        await client.close()

    assert result["content"] == b""
    assert result["status_code"] == HTTPStatus.NO_CONTENT
    assert result["headers"]["Content-Type"] == ""
