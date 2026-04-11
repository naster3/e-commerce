from __future__ import annotations

import asyncio
import sys
from uuid import uuid4

from fastapi import Request

from shared.http import JsonBodyError, parse_json_object
from shared.runtime import env_runtime_settings, load_module_from_file


def _build_request(body: bytes, headers: list[tuple[bytes, bytes]] | None = None) -> Request:
    messages = [{"type": "http.request", "body": body, "more_body": False}]

    async def receive():
        if messages:
            return messages.pop(0)
        return {"type": "http.disconnect"}

    scope = {
        "type": "http",
        "method": "POST",
        "path": "/",
        "headers": headers or [],
    }
    return Request(scope, receive)


def test_parse_json_object_accepts_body_without_content_length():
    request = _build_request(
        b'{"order_id":"abc123"}',
        headers=[(b"content-type", b"application/json")],
    )

    payload = asyncio.run(parse_json_object(request, required=False))

    assert payload == {"order_id": "abc123"}


def test_parse_json_object_uses_missing_message_for_empty_required_body():
    request = _build_request(b"", headers=[(b"content-type", b"application/json")])

    try:
        asyncio.run(
            parse_json_object(
                request,
                required=True,
                missing_message="Body requerido",
            )
        )
    except JsonBodyError as exc:
        assert str(exc) == "Body requerido"
    else:
        raise AssertionError("parse_json_object deberia fallar con body vacio requerido")


def test_parse_json_object_rejects_non_object_json_payload():
    request = _build_request(
        b'["uno","dos"]',
        headers=[(b"content-type", b"application/json")],
    )

    try:
        asyncio.run(
            parse_json_object(
                request,
                required=True,
                object_message="Debe ser un objeto",
            )
        )
    except JsonBodyError as exc:
        assert str(exc) == "Debe ser un objeto"
    else:
        raise AssertionError("parse_json_object deberia rechazar JSON que no sea objeto")


def test_load_module_from_file_reloads_when_same_name_points_to_another_file(tmp_path):
    first_file = tmp_path / "first_module.py"
    second_file = tmp_path / "second_module.py"
    module_name = f"shared_runtime_test_{uuid4().hex}"

    first_file.write_text("VALUE = 'first'\n", encoding="utf-8")
    second_file.write_text("VALUE = 'second'\n", encoding="utf-8")

    try:
        first_module = load_module_from_file(module_name, first_file)
        second_module = load_module_from_file(module_name, second_file)

        assert first_module.VALUE == "first"
        assert second_module.VALUE == "second"
        assert second_module.__file__ == str(second_file.resolve())
    finally:
        sys.modules.pop(module_name, None)


def test_load_module_from_file_restores_previous_module_when_reload_fails(tmp_path):
    first_file = tmp_path / "first_module.py"
    broken_file = tmp_path / "broken_module.py"
    module_name = f"shared_runtime_restore_{uuid4().hex}"

    first_file.write_text("VALUE = 'stable'\n", encoding="utf-8")
    broken_file.write_text("raise RuntimeError('boom while loading')\n", encoding="utf-8")

    try:
        stable_module = load_module_from_file(module_name, first_file)

        try:
            load_module_from_file(module_name, broken_file)
        except RuntimeError as exc:
            assert str(exc) == "boom while loading"
        else:
            raise AssertionError("La segunda carga deberia fallar")

        assert sys.modules[module_name] is stable_module
        assert stable_module.VALUE == "stable"
    finally:
        sys.modules.pop(module_name, None)


def test_env_runtime_settings_uses_shared_boolean_parsing(monkeypatch):
    monkeypatch.setenv("APP_DEBUG", "1")

    host, port, debug = env_runtime_settings(
        app_env="production",
        host_keys=("APP_HOST",),
        port_keys=("APP_PORT",),
        debug_keys=("APP_DEBUG",),
        default_host="127.0.0.1",
        default_port=9000,
    )

    assert host == "127.0.0.1"
    assert port == 9000
    assert debug is True


def test_env_runtime_settings_uses_environment_defaults_for_debug(monkeypatch):
    monkeypatch.delenv("APP_DEBUG", raising=False)

    _, _, development_debug = env_runtime_settings(
        app_env="development",
        host_keys=("APP_HOST",),
        port_keys=("APP_PORT",),
        debug_keys=("APP_DEBUG",),
    )
    _, _, production_debug = env_runtime_settings(
        app_env="production",
        host_keys=("APP_HOST",),
        port_keys=("APP_PORT",),
        debug_keys=("APP_DEBUG",),
    )

    assert development_debug is True
    assert production_debug is False
