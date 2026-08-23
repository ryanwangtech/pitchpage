import json
from pathlib import Path

import pytest

from pitchpage.model import Business, SiteConfig

FIXTURES = Path(__file__).parent / "fixtures"
GOLDENS = Path(__file__).parent / "goldens"


def pytest_addoption(parser):
    parser.addoption(
        "--update-golden",
        action="store_true",
        help="rewrite tests/goldens/*.html from the current templates",
    )


@pytest.fixture
def update_golden(request):
    return request.config.getoption("--update-golden")


def load_fixture_json(name: str) -> dict:
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


@pytest.fixture
def biz_cafe() -> Business:
    return Business.model_validate(load_fixture_json("biz_cafe.json"))


@pytest.fixture
def biz_plumber() -> Business:
    return Business.model_validate(load_fixture_json("biz_plumber.json"))


@pytest.fixture
def site_config() -> SiteConfig:
    return SiteConfig.from_toml(FIXTURES / "pitchpage.toml")
