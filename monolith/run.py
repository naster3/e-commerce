from __future__ import annotations

import os

import uvicorn

from monolith_fastapi.app import application


if __name__ == "__main__":
    host = os.getenv("MONOLITH_HOST", "127.0.0.1")
    port = int(os.getenv("MONOLITH_PORT", "5000"))
    reload_enabled = os.getenv("MONOLITH_DEBUG", "true").lower() == "true"
    uvicorn.run(
        "monolith_fastapi.app:application",
        host=host,
        port=port,
        reload=reload_enabled,
        factory=False,
    )
