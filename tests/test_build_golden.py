from pathlib import Path

import pytest

from pitchpage.build import build_site, slugify
from pitchpage.copywriter import template_copy

FIXTURES = Path(__file__).parent / "fixtures"
GOLDENS = Path(__file__).parent / "goldens"


def _build(biz, theme, out_dir, config):
    return build_site(
        biz, theme, out_dir, config, template_copy(biz), base_dir=FIXTURES
    )


@pytest.mark.parametrize("theme", ["clean", "bold"])
def test_golden(theme, biz_cafe, site_config, tmp_path, update_golden):
    index = _build(biz_cafe, theme, tmp_path / theme, site_config)
    rendered = index.read_bytes()
    golden = GOLDENS / f"{theme}.html"
    if update_golden:
        golden.write_bytes(rendered)
        pytest.skip("golden updated")
    assert rendered == golden.read_bytes()


def test_no_config_means_no_banner(biz_cafe, tmp_path):
    index = _build(biz_cafe, "clean", tmp_path, None)
    html = index.read_text(encoding="utf-8")
    assert "pp-banner" not in html
    assert "pitchpage-banner" not in html


def test_local_photo_copied_and_src_rewritten(biz_cafe, site_config, tmp_path):
    index = _build(biz_cafe, "clean", tmp_path, site_config)
    assert (tmp_path / "assets" / "hero.jpg").read_bytes() == (
        FIXTURES / "photos" / "hero.jpg"
    ).read_bytes()
    html = index.read_text(encoding="utf-8")
    assert 'url("assets/hero.jpg")' in html
    assert "photos/hero.jpg" not in html


def test_url_photo_passed_through(biz_cafe, tmp_path):
    biz = biz_cafe.model_copy(update={"photos": ["https://cdn.example/hero.jpg"]})
    index = _build(biz, "clean", tmp_path, None)
    html = index.read_text(encoding="utf-8")
    assert 'url("https://cdn.example/hero.jpg")' in html
    assert 'property="og:image" content="https://cdn.example/hero.jpg"' in html
    assert not (tmp_path / "assets").exists()


def test_slugify():
    assert slugify("Sunrise Cafe") == "sunrise-cafe"
    assert slugify("Reyes Plumbing Co") == "reyes-plumbing-co"
    assert slugify("  --Wéird / Name!! ") == "w-ird-name"
