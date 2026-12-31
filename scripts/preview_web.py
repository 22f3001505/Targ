"""Serve the built web client and FastAPI together on loopback for local demos."""

import sys
from pathlib import Path

import uvicorn
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles


ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "Vercel_Frontend" / "dist"


def main() -> None:
    if not (WEB / "index.html").is_file():
        raise SystemExit("Build the client first: npm --prefix Vercel_Frontend run build")

    sys.path.insert(0, str(ROOT / "FastAPI_Backend"))
    from main import app as api, lifespan

    # Mounted applications do not receive lifespan events automatically.
    preview = FastAPI(
        docs_url=None, redoc_url=None, openapi_url=None, lifespan=lifespan
    )
    preview.mount("/api", api)
    preview.mount("/", StaticFiles(directory=WEB, html=True))
    uvicorn.run(preview, host="127.0.0.1", port=4173)


if __name__ == "__main__":
    main()
