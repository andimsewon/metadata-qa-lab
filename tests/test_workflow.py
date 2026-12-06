"""The complete local run, its labelling, and agreement between README and report."""

import json
import re
import shutil

import pytest
from conftest import REPO

from metadata_qa import DataError
from metadata_qa.compare import load_config, run_comparison
from metadata_qa.demo import main
from metadata_qa.prompts import load_template, render
from metadata_qa.report import readme_table

CONFIG = REPO / "configs/fixture_demo.json"


@pytest.fixture(scope="module")
def result():
    return run_comparison(load_config(CONFIG))


def test_fixture_counts_checked_by_hand(result):
    # Checked by hand against examples/outputs/*.fixture.jsonl and docs/case-studies.md.
    v1, v2 = result["runs"]["demo_v1"], result["runs"]["demo_v2"]
    assert v1["counts"] == {"attempted": 16, "responses": 16, "request_failed": 0,
                            "unparseable": 1, "invalid": 1, "valid": 14}
    assert v2["counts"]["valid"] == 16
    pairs = lambda run, key: (run["metrics"][key].numerator, run["metrics"][key].denominator)
    assert pairs(v1, "use_cases_acceptable") == (5, 15)
    assert pairs(v1, "country_unsupported") == (11, 25)
    assert v1["diagnostics"]["country_wrong_role"] == 4
    assert pairs(v2, "country_omitted") == (1, 17)
    assert pairs(v2, "review_appropriate") == (15, 16)
    assert v2["diagnostics"]["review_over_abstaining"] == 1


def test_demo_writes_labelled_report(tmp_path, capsys):
    assert main(["--config", str(CONFIG), "--out", str(tmp_path)]) == 0
    report = (tmp_path / "fixture_demo_report.md").read_text(encoding="utf-8")
    metrics = json.loads((tmp_path / "fixture_demo_metrics.json").read_text(encoding="utf-8"))
    assert report.startswith("# Evaluation report: Illustrative fixture evaluation")
    assert "They are not model responses." in report
    assert metrics["provenance"]["run_type"] == "fixture"
    assert metrics["provenance"]["model"].startswith("not applicable")
    assert metrics["runs"]["demo_v1"]["metrics"]["schema_valid"] == {
        "numerator": 14, "denominator": 16, "rate": 0.875, "note": "valid outputs / attempted records"}
    assert "Illustrative fixture evaluation" in capsys.readouterr().out


def test_readme_table_matches_generated_results(result):
    readme = (REPO / "README.md").read_text(encoding="utf-8")
    block = re.search(r"<!-- results:start -->\n(.*?)\n<!-- results:end -->", readme, re.DOTALL)
    assert block, "README results block not found"
    assert block.group(1).strip() == readme_table(result).strip()


def test_missing_config_fails_clearly(tmp_path, capsys):
    assert main(["--config", str(tmp_path / "nope.json")]) == 2
    assert "configuration not found" in capsys.readouterr().err


def test_model_run_needs_model_details(tmp_path):
    config = json.loads(CONFIG.read_text(encoding="utf-8"))
    config["run_type"] = "model"
    path = tmp_path / "configs" / "model.json"
    path.parent.mkdir()
    path.write_text(json.dumps(config), encoding="utf-8")
    with pytest.raises(DataError, match="needs a 'model' object"):
        load_config(path)


def test_fixture_outputs_cannot_be_evaluated_as_a_model_run(tmp_path):
    for folder in ("schemas", "data", "prompts", "examples"):
        shutil.copytree(REPO / folder, tmp_path / folder)
    config = json.loads(CONFIG.read_text(encoding="utf-8"))
    config["run_type"] = "model"
    config["model"] = {"id": "example-model", "settings": {}}
    (tmp_path / "configs").mkdir()
    path = tmp_path / "configs" / "model.json"
    path.write_text(json.dumps(config), encoding="utf-8")
    with pytest.raises(DataError, match="does not match run type 'model'"):
        run_comparison(load_config(path))


def test_missing_output_file_fails_clearly(tmp_path):
    config = json.loads(CONFIG.read_text(encoding="utf-8"))
    config["root"] = str(REPO)
    config["runs"][0]["outputs"] = "examples/outputs/missing.jsonl"
    path = tmp_path / "config.json"
    path.write_text(json.dumps(config), encoding="utf-8")
    with pytest.raises(DataError, match="outputs for demo_v1 not found"):
        run_comparison(load_config(path))


@pytest.mark.parametrize("name", ["demo_v1", "demo_v2"])
def test_prompts_render_without_leftover_placeholders(name, taxonomy):
    template = load_template(REPO / f"prompts/{name}.md")
    record = {"record_id": "SYN-005", "source_text": "Kivu Cool Hub rents cold rooms."}
    text = render(template, record, taxonomy)
    assert "Kivu Cool Hub rents cold rooms." in text
    assert not re.search(r"\{[a-z_]+\}", text)
    if name == "demo_v2":
        assert "Post-harvest and markets: Storage and cold chain;" in text
        assert "At most 3 labels." in text


def test_unknown_placeholder_fails(taxonomy):
    with pytest.raises(DataError, match="unknown placeholders"):
        render("{source_text} {country_list}", {"record_id": "SYN-001", "source_text": "x"}, taxonomy)
