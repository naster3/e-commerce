from __future__ import annotations

import os

import uvicorn

from app import application


if __name__ == "__main__":
    host = os.getenv("MONOLITH_HOST", "0.0.0.0")
    port = int(os.getenv("MONOLITH_PORT", "8000"))
    reload_enabled = os.getenv("MONOLITH_DEBUG", "true").lower() == "true"
    uvicorn.run(
        "monolith_fastapi.app:application",
        host=host,
        port=port,
        reload=reload_enabled,
        factory=False,
    )
