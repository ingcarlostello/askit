"""Writes the API's OpenAPI document, the one /openapi.json serves, to a file,
without starting the server or calling any service. CI builds the web's types
from it and compares them with apps/web/src/lib/api/schema.d.ts.

    uv run --env-file .env.example python scripts/export_openapi.py openapi.json

The settings only need the right shape, and the example values have it; a
variable missing from .env.example fails here too.
"""

import json
import sys
from pathlib import Path

from askit_api.main import create_app

if __name__ == "__main__":
    document = create_app().openapi()
    Path(sys.argv[1]).write_text(json.dumps(document, indent=2) + "\n", encoding="utf-8")
