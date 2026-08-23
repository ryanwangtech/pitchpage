"""Headline/tagline/blurb generation: deterministic templates, optional Claude rewrite."""

import json
import sys
from dataclasses import dataclass, field

from .model import Business


@dataclass
class Copy:
    headline: str
    tagline: str
    blurbs: dict[str, str] = field(default_factory=dict)


# Substring match on category, first bucket wins, order fixed:
# food_drink, beauty, trades, health, fitness, auto, retail, default.
_BUCKETS: list[tuple[tuple[str, ...], dict]] = [
    (
        ("cafe", "coffee", "restaurant", "bakery", "bar", "pizza", "diner", "food"),
        {
            "headline": "{name} — worth the trip",
            "tagline": "Fresh, local, and made with care. Come hungry.",
            "blurbs": [
                "Our {service} keeps regulars coming back — try it once and you'll see why.",
                "House-made {service}, done right every single day.",
                "Ask about our {service} — a neighborhood favorite.",
            ],
        },
    ),
    (
        ("hair_salon", "barber", "nail_salon", "spa", "beauty", "salon"),
        {
            "headline": "Look your best at {name}",
            "tagline": "Walk out feeling brand new.",
            "blurbs": [
                "Professional {service} tailored to you, not a template.",
                "Relax while our team takes care of your {service}.",
                "Book a {service} and see the difference experience makes.",
            ],
        },
    ),
    (
        ("plumber", "electrician", "roofer", "hvac", "contractor", "landscap", "handyman"),
        {
            "headline": "{name} gets it done right",
            "tagline": "Licensed, insured, and on time — the way it should be.",
            "blurbs": [
                "Reliable {service} with upfront pricing and no surprises.",
                "From small fixes to big jobs, our {service} is built to last.",
                "Call today for {service} — free estimates, honest advice.",
            ],
        },
    ),
    (
        ("dentist", "doctor", "chiropractor", "veterinarian", "clinic", "physio", "health"),
        {
            "headline": "Care you can count on at {name}",
            "tagline": "Modern care with an old-fashioned bedside manner.",
            "blurbs": [
                "Gentle, thorough {service} for the whole family.",
                "Our {service} puts your comfort first, every visit.",
                "Schedule your {service} today — new patients welcome.",
            ],
        },
    ),
    (
        ("gym", "yoga", "fitness", "pilates", "crossfit", "martial"),
        {
            "headline": "Get stronger at {name}",
            "tagline": "Every level welcome. Show up — we handle the rest.",
            "blurbs": [
                "Our {service} meets you where you are and pushes you further.",
                "Small-group {service} with coaching that actually coaches.",
                "Try a {service} session free — no pressure, just progress.",
            ],
        },
    ),
    (
        ("car_repair", "car_wash", "car_dealer", "auto", "mechanic", "tire"),
        {
            "headline": "{name}: honest work, fair prices",
            "tagline": "Straight answers and quality service for your vehicle.",
            "blurbs": [
                "Fast, transparent {service} — we explain before we fix.",
                "Certified {service} you can trust, backed by our guarantee.",
                "Drop in for {service}; most jobs done same day.",
            ],
        },
    ),
    (
        ("store", "florist", "shop", "boutique", "retail", "market"),
        {
            "headline": "Find it at {name}",
            "tagline": "Curated, local, and worth browsing in person.",
            "blurbs": [
                "Hand-picked {service} you won't find in the big-box aisles.",
                "Our {service} selection changes often — stop by and see what's new.",
                "Friendly help choosing the right {service}, every time.",
            ],
        },
    ),
]

_DEFAULT = {
    "headline": "Welcome to {name}",
    "tagline": "Proudly serving the neighborhood.",
    "blurbs": [
        "Quality {service} from people who care about the details.",
        "Our {service} is built on years of local trust.",
        "Get in touch about {service} — we're happy to help.",
    ],
}


def _bucket_for(category: str) -> dict:
    cat = category.lower()
    for keywords, bucket in _BUCKETS:
        if any(k in cat for k in keywords):
            return bucket
    return _DEFAULT


def template_copy(biz: Business) -> Copy:
    bucket = _bucket_for(biz.category)
    blurbs = {}
    for i, svc in enumerate(biz.services):
        fmt = bucket["blurbs"][i % len(bucket["blurbs"])]
        blurbs[svc.name] = fmt.format(name=biz.name, service=svc.name)
    return Copy(
        headline=bucket["headline"].format(name=biz.name),
        tagline=bucket["tagline"].format(name=biz.name),
        blurbs=blurbs,
    )


def claude_copy(biz: Business, client=None) -> Copy:
    try:
        if client is None:
            from anthropic import Anthropic

            client = Anthropic()
        prompt = (
            "Rewrite marketing copy for this local business. Respond with strict JSON only: "
            '{"headline": str, "tagline": str, "blurbs": {service_name: blurb}}. '
            "Keep it grounded — no hype words. Business data:\n"
            + biz.model_dump_json(indent=2)
        )
        message = client.messages.create(
            model="claude-opus-5",
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}],
        )
        text = message.content[0].text.strip()
        if text.startswith("```"):
            text = text.split("\n", 1)[1].rsplit("```", 1)[0].strip()
        data = json.loads(text)
        return Copy(
            headline=data["headline"],
            tagline=data["tagline"],
            blurbs=dict(data.get("blurbs", {})),
        )
    except Exception as exc:  # any failure falls back to the deterministic path
        print(f"pitchpage: Claude copywriter failed ({exc}); using templates", file=sys.stderr)
        return template_copy(biz)
