#!/usr/bin/env python3
"""
AuraSync Phase 4 — Server Entrypoint

Usage:
    python run_phase4.py                    # start server
    python run_phase4.py --check-config     # validate .env
    python run_phase4.py --port 9000        # custom port
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))


def cmd_check_config():
    from api.config import Config
    print("\n  AuraSync Phase 4 — Config Check")
    print("  " + "─" * 50)
    errors = Config.validate()
    print(f"  LLM      : {Config.llm_provider()} / {Config.LLM_MODEL}")
    key = (Config.OPENAI_API_KEY or Config.GEMINI_API_KEY)
    print(f"  API key  : {key[:8]}..." if key else "  API key  : NOT SET")
    if Config.OPENAI_BASE_URL:
        print(f"  Base URL : {Config.OPENAI_BASE_URL}")
    print(f"  MongoDB  : {Config.MONGODB_URI}")
    print(f"  Host     : {Config.HOST}:{Config.PORT}")
    if errors:
        print()
        for e in errors:
            print(f"  ERROR: {e}")
        sys.exit(1)
    else:
        print("\n  Config looks good.")


def main():
    parser = argparse.ArgumentParser(description="AuraSync Phase 4 — FastAPI server")
    parser.add_argument("--check-config", action="store_true",
                        help="Validate .env config and exit")
    parser.add_argument("--host", default=None, help="Override HOST")
    parser.add_argument("--port", type=int, default=None, help="Override PORT")
    parser.add_argument("--no-reload", action="store_true",
                        help="Disable auto-reload (use in production)")
    args = parser.parse_args()

    if args.check_config:
        cmd_check_config()
        return

    from api.config import Config
    host   = args.host or Config.HOST
    port   = args.port or Config.PORT
    reload = Config.RELOAD and not args.no_reload

    print(f"\n  Starting AuraSync API on http://{host}:{port}")
    print(f"  Swagger docs → http://{host}:{port}/docs")
    print(f"  Auto-reload  : {'on' if reload else 'off'}\n")

    import uvicorn
    uvicorn.run(
        "api.app:app",
        host=host,
        port=port,
        reload=reload,
        log_level="info",
    )


if __name__ == "__main__":
    main()
