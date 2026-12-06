"""Fill a prompt template with one record. Used to inspect prompts and for any future model run.

    python -m metadata_qa.prompts prompts/demo_v2.md SYN-005
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from . import DataError
from .io import index_by_id, load_jsonl, require_file
from .taxonomy import Taxonomy, load_taxonomy

_TEMPLATE = re.compile(r"```text\n(.*?)\n```", re.DOTALL)
_PLACEHOLDER = re.compile(r"\{([a-z_]+)\}")


def load_template(path: Path) -> str:
    """The template is the first ```text block of the prompt file."""
    match = _TEMPLATE.search(require_file(path, "prompt").read_text(encoding="utf-8"))
    if not match:
        raise DataError(f"no ```text block in {path}")
    return match.group(1)


def render(template: str, record: dict, taxonomy: Taxonomy) -> str:
    values = {
        "record_id": record["record_id"],
        "source_text": record["source_text"],
        "labels": taxonomy.flat_list(),
        "area_map": taxonomy.area_map(),
        "max_labels": str(taxonomy.max_labels),
    }
    unknown = set(_PLACEHOLDER.findall(template)) - set(values)
    if unknown:
        raise DataError(f"template uses unknown placeholders: {sorted(unknown)}")
    return _PLACEHOLDER.sub(lambda m: values[m.group(1)], template)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Print a filled prompt for one record.")
    parser.add_argument("prompt", type=Path)
    parser.add_argument("record_id")
    parser.add_argument("--records", type=Path, default=Path("data/synthetic/records.jsonl"))
    parser.add_argument("--taxonomy", type=Path, default=Path("data/synthetic/demo_taxonomy.json"))
    args = parser.parse_args(argv)
    try:
        records = index_by_id(load_jsonl(args.records, "records"), "records")
        if args.record_id not in records:
            raise DataError(f"unknown record_id: {args.record_id}")
        print(render(load_template(args.prompt), records[args.record_id], load_taxonomy(args.taxonomy)))
    except DataError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
