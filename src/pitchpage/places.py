"""Google Places API (New) Place Details client and normalizer.

No scraping: this talks only to the official, documented API with the user's own key.
"""

import json
import urllib.request
from collections.abc import Callable

from .model import Business, Testimonial

FIELD_MASK = (
    "displayName,formattedAddress,nationalPhoneNumber,websiteUri,"
    "regularOpeningHours,rating,userRatingCount,reviews,primaryType,types"
)

Transport = Callable[[str, dict[str, str]], dict]


def _urllib_transport(url: str, headers: dict[str, str]) -> dict:
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req) as resp:
        return json.load(resp)


def fetch_place(place_id: str, api_key: str, transport: Transport | None = None) -> dict:
    transport = transport or _urllib_transport
    url = f"https://places.googleapis.com/v1/places/{place_id}"
    headers = {"X-Goog-Api-Key": api_key, "X-Goog-FieldMask": FIELD_MASK}
    return transport(url, headers)


def normalize(raw: dict) -> Business:
    testimonials = []
    for review in raw.get("reviews", []):
        rating = review.get("rating")
        if rating is None or rating < 4:
            continue
        quote = review.get("text", {}).get("text", "")
        if not quote:
            continue
        testimonials.append(
            Testimonial(
                quote=quote[:280],
                author=review.get("authorAttribution", {}).get("displayName", "A customer"),
                rating=rating,
            )
        )
        if len(testimonials) == 3:
            break

    types = raw.get("types", [])
    return Business(
        name=raw.get("displayName", {}).get("text", "") or "Unnamed business",
        category=raw.get("primaryType") or (types[0] if types else "business"),
        phone=raw.get("nationalPhoneNumber", ""),
        address=raw.get("formattedAddress", ""),
        website=raw.get("websiteUri", ""),
        hours=raw.get("regularOpeningHours", {}).get("weekdayDescriptions", []),
        rating=raw.get("rating"),
        review_count=raw.get("userRatingCount"),
        testimonials=testimonials,
    )
