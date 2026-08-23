import json
from pathlib import Path

from pitchpage.cli import main

FIXTURES = Path(__file__).parent / "fixtures"


def test_init_writes_template(tmp_path, capsys):
    target = tmp_path / "biz.json"
    assert main(["init", str(target)]) == 0
    data = json.loads(target.read_text(encoding="utf-8"))
    assert data["name"] == "Business Name"
    assert "_instructions" in data


def test_init_refuses_overwrite_without_force(tmp_path, capsys):
    target = tmp_path / "biz.json"
    target.write_text("{}", encoding="utf-8")
    assert main(["init", str(target)]) == 1
    assert "already exists" in capsys.readouterr().err
    assert main(["init", str(target), "--force"]) == 0
    assert json.loads(target.read_text(encoding="utf-8"))["name"] == "Business Name"


def test_fetch_without_api_key_errors(tmp_path, monkeypatch, capsys):
    monkeypatch.delenv("GOOGLE_PLACES_API_KEY", raising=False)
    assert main(["fetch", "ChIJx", "-o", str(tmp_path / "biz.json")]) == 1
    assert "GOOGLE_PLACES_API_KEY" in capsys.readouterr().err


def test_build_single(tmp_path, monkeypatch, capsys):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    out = tmp_path / "out"
    code = main(
        [
            "build",
            str(FIXTURES / "biz_cafe.json"),
            "--config",
            str(FIXTURES / "pitchpage.toml"),
            "-o",
            str(out),
        ]
    )
    assert code == 0
    assert (out / "index.html").exists()
    assert (out / "assets" / "hero.jpg").exists()


def test_build_all_batch(tmp_path, monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    out = tmp_path / "out"
    code = main(
        [
            "build",
            "--all",
            "--no-llm",
            str(FIXTURES / "biz_cafe.json"),
            str(FIXTURES / "biz_plumber.json"),
            "--config",
            str(FIXTURES / "pitchpage.toml"),
            "-o",
            str(out),
        ]
    )
    assert code == 0
    assert (out / "sunrise-cafe" / "index.html").exists()
    assert (out / "reyes-plumbing-co" / "index.html").exists()


def test_multiple_inputs_without_all_errors(tmp_path, capsys):
    code = main(
        [
            "build",
            str(FIXTURES / "biz_cafe.json"),
            str(FIXTURES / "biz_plumber.json"),
            "-o",
            str(tmp_path / "out"),
        ]
    )
    assert code == 1
    assert "--all" in capsys.readouterr().err


def test_missing_config_noted_on_stderr(tmp_path, monkeypatch, capsys):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    code = main(
        [
            "build",
            str(FIXTURES / "biz_plumber.json"),
            "--config",
            str(tmp_path / "nope.toml"),
            "-o",
            str(tmp_path / "out"),
        ]
    )
    assert code == 0
    assert "without the outreach banner" in capsys.readouterr().err
    html = (tmp_path / "out" / "index.html").read_text(encoding="utf-8")
    assert "pp-banner" not in html


def test_invalid_biz_json_errors(tmp_path, capsys):
    bad = tmp_path / "bad.json"
    bad.write_text('{"name": ""}', encoding="utf-8")
    assert main(["build", str(bad), "-o", str(tmp_path / "out")]) == 1
    assert "invalid business file" in capsys.readouterr().err
