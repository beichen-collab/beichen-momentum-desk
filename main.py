"""Sandbox entrypoint for predicted-stocks-week-01.

Copies PREDICTED.json from the repository root (/bot) to
/output/PREDICTED.json. The sandbox runs offline with no secrets;
live paper trading runs outside it via bot.py.
"""

from __future__ import annotations

import json
import os
import shutil
import sys
from pathlib import Path


def main() -> int:
    bot_dir = Path(os.environ.get("MAKEFUN_BOT_DIR", "/bot"))
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    output_dir.mkdir(parents=True, exist_ok=True)
    src = bot_dir / "PREDICTED.json"
    dst = output_dir / "PREDICTED.json"
    try:
        # Fail loudly on a malformed bind file instead of copying garbage:
        # the grader expects handle + order + signed receipt.
        doc = json.loads(src.read_text(encoding="utf-8"))
        if not doc.get("handle") or not doc.get("order") or not doc.get("receipt"):
            print("PREDICTED.json missing handle/order/receipt", file=sys.stderr)
            return 1
        shutil.copyfile(src, dst)
    except OSError as exc:
        print(f"PREDICTED.json could not be copied from {bot_dir}: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
