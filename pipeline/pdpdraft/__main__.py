"""CLI: python -m pdpdraft <doc> <intake.json> [--baseline] [--out FILE]"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from .intake import ClinicIntake
from .pipeline import review_packet, run
from .specs import DOCUMENTS


def main() -> None:
    ap = argparse.ArgumentParser(description="Draft a PP 33/2026 document for a clinic, with citation checks.")
    ap.add_argument("doc", choices=sorted(DOCUMENTS))
    ap.add_argument("intake", type=Path)
    ap.add_argument("--baseline", action="store_true", help="no-LLM extractive drafter (no credentials needed)")
    ap.add_argument("--out", type=Path)
    a = ap.parse_args()
    intake = ClinicIntake.model_validate(json.loads(a.intake.read_text(encoding="utf-8")))
    if a.baseline:
        from .baseline import ExtractiveDrafter
        drafter = ExtractiveDrafter()
    else:
        from .draft import ClaudeDrafter
        drafter = ClaudeDrafter()
    md = review_packet(a.doc, intake, run(a.doc, intake, drafter))
    if a.out:
        a.out.parent.mkdir(parents=True, exist_ok=True)
        a.out.write_text(md, encoding="utf-8")
    print(md)


if __name__ == "__main__":
    main()
