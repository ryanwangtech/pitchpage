from pathlib import Path

import pytest
from pydantic import ValidationError

from pitchpage import model
from pitchpage.model import INIT_TEMPLATE, Business, SiteConfig

FIXTURES = Path(__file__).parent / "fixtures"


def test_init_template_parses_into_business():
    biz = Business.model_validate(INIT_TEMPLATE)
    assert biz.name == "Business Name"
    assert biz.services[0].name == "First service"


def test_underscore_keys_ignored():
    biz = Business.model_validate({"name": "X", "_instructions": ["ignore me"], "_note": 1})
    assert biz.name == "X"


def test_defaults_applied():
    biz = Business(name="X")
    assert biz.category == "business"
    assert biz.brand_color == "#2563eb"
    assert biz.hours == [] and biz.services == [] and biz.photos == []
    assert biz.rating is None and biz.review_count is None


@pytest.mark.parametrize("color", ["red", "#12345", "#12345g", "2563eb", "#1234567"])
def test_bad_brand_color_rejected(color):
    with pytest.raises(ValidationError):
        Business(name="X", brand_color=color)


def test_testimonial_rating_out_of_range_rejected():
    with pytest.raises(ValidationError):
        model.Testimonial(quote="hi", rating=6)
    with pytest.raises(ValidationError):
        model.Testimonial(quote="hi", rating=0)


def test_empty_name_rejected():
    with pytest.raises(ValidationError):
        Business(name="")


def test_effective_maps_query():
    assert Business(name="X", address="1 Way").effective_maps_query() == "X 1 Way"
    assert Business(name="X", maps_query="custom").effective_maps_query() == "custom"


def test_site_config_banner_text():
    cfg = SiteConfig.from_toml(FIXTURES / "pitchpage.toml")
    assert cfg.banner_text("Sunrise Cafe") == (
        "Demo built for Sunrise Cafe by Ryan Wang — want it live? "
        "ryanwangtech@gmail.com · Feedback: https://forms.example/pitchpage-feedback"
    )
    bare = SiteConfig(name="Ryan Wang")
    assert bare.banner_text("X") == "Demo built for X by Ryan Wang"
