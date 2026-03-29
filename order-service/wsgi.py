"""ASGI entrypoint kept for deployment compatibility."""

from __future__ import annotations

import uvicorn

from app import create_app, get_runtime_settings

app = create_app()

if __name__ == "__main__":
    host, port, _debug = get_runtime_settings()
    uvicorn.run(app, host=host, port=port)
