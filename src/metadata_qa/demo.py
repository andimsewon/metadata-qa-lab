"""Run the local fixture demonstration.

    python -m metadata_qa.demo                 # uses configs/fixture_demo.json
    python -m metadata_qa.demo --config PATH   # any comparison configuration

Writes <report_name>_report.md and <report_name>_metrics.json to the output
directory named in the configuration. No network access and no credentials.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import DataError
from .compare import load_config, run_comparison
from .report import readme_table, render_markdown, to_json

DEFAULT_CONFIG = Path("configs/fixture_demo.json")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG, help="comparison configuration (JSON)")
    parser.add_argument("--out", type=Path, default=None, help="override the output directory")
    args = parser.parse_args(argv)

    try:
        if not args.config.is_file():
            raise DataError(
                f"configuration not found: {args.config}. Run from the repository root or pass --config."
            )
        config = load_config(args.config)
        result = run_comparison(config)
    except DataError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    out_dir = args.out or config.resolve(config.data["output_dir"])
    out_dir.mkdir(parents=True, exist_ok=True)
    name = config.data["report_name"]
    report_path = out_dir / f"{name}_report.md"
    metrics_path = out_dir / f"{name}_metrics.json"
    report_path.write_text(render_markdown(result), encoding="utf-8")
    metrics_path.write_text(to_json(result), encoding="utf-8")

    prov = result["provenance"]
    print(f"{prov['run_type_label']} ({prov['run_id']})")
    print(readme_table(result))
    print(f"\nReport:  {report_path}\nMetrics: {metrics_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
