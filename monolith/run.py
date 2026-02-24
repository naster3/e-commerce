from __future__ import annotations

import os

from werkzeug.serving import run_simple

from app import application


if __name__ == "__main__":
    host = os.getenv("MONOLITH_HOST", "0.0.0.0")
    port = int(os.getenv("MONOLITH_PORT", "5000"))
    debug = os.getenv("MONOLITH_DEBUG", "true").lower() == "true"
    threaded = os.getenv("MONOLITH_THREADED", "true").lower() == "true"
    run_simple(
        host,
        port,
        application,
        use_debugger=debug,
        use_reloader=debug,
        threaded=threaded,
    )
