"""Business and site config models — the input contract for everything downstream."""

import tomllib
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field


class Service(BaseModel):
    model_config = ConfigDict(extra="ignore")

    name: str
    blurb: str = ""


class Testimonial(BaseModel):
    model_config = ConfigDict(extra="ignore")

    quote: str
    author: str = "A customer"
    rating: int | None = Field(default=None, ge=1, le=5)


class Business(BaseModel):
    model_config = ConfigDict(extra="ignore")

    name: str = Field(min_length=1)
    category: str = "business"
    phone: str = ""
    address: str = ""
    website: str = ""
    maps_query: str = ""
    hours: list[str] = []
    services: list[Service] = []
    testimonials: list[Testimonial] = []
    photos: list[str] = []
    brand_color: str = Field(default="#2563eb", pattern=r"^#[0-9a-fA-F]{6}$")
    rating: float | None = None
    review_count: int | None = None

    def effective_maps_query(self) -> str:
        return self.maps_query or f"{self.name} {self.address}".strip()


class SiteConfig(BaseModel):
    name: str
    email: str = ""
    feedback_url: str = ""

    @classmethod
    def from_toml(cls, path: str | Path) -> "SiteConfig":
        with open(path, "rb") as f:
            data = tomllib.load(f)
        return cls(**data.get("author", {}))

    def banner_text(self, business: str) -> str:
        text = f"Demo built for {business} by {self.name}"
        if self.email or self.feedback_url:
            text += " — want it live?"
            if self.email:
                text += f" {self.email}"
            if self.feedback_url:
                text += f" · Feedback: {self.feedback_url}"
        return text


INIT_TEMPLATE = {
    "_instructions": [
        "Fill this in by hand, or start from 'pitchpage fetch PLACE_ID'.",
        "Keys starting with '_' are ignored.",
        "photos: local paths relative to this file, or http(s) URLs. First photo is the hero.",
        "hours: weekday-description strings like 'Monday: 9:00 AM - 5:00 PM'.",
        "services: leave blurb empty to let the copywriter fill it in.",
        "brand_color: hex like #2563eb.",
    ],
    "name": "Business Name",
    "category": "business",
    "phone": "",
    "address": "",
    "website": "",
    "maps_query": "",
    "hours": [],
    "services": [{"name": "First service", "blurb": ""}],
    "testimonials": [{"quote": "Great work!", "author": "A customer", "rating": 5}],
    "photos": [],
    "brand_color": "#2563eb",
}
