import json
from pathlib import Path

from pitchpage.places import FIELD_MASK, fetch_place, normalize

FIXTURES = Path(__file__).parent / "fixtures"
RAW = json.loads((FIXTURES / "place_details_cafe.json").read_text(encoding="utf-8"))


def test_fetch_place_url_and_headers():
    calls = []

    def transport(url, headers):
        calls.append((url, headers))
        return RAW

    result = fetch_place("ChIJtest123", "sk-fake-key", transport=transport)
    assert result is RAW
    assert calls == [
        (
            "https://places.googleapis.com/v1/places/ChIJtest123",
            {
                "X-Goog-Api-Key": "sk-fake-key",
                "X-Goog-FieldMask": FIELD_MASK,
            },
        )
    ]


def test_field_mask_pinned():
    assert FIELD_MASK == (
        "displayName,formattedAddress,nationalPhoneNumber,websiteUri,"
        "regularOpeningHours,rating,userRatingCount,reviews,primaryType,types"
    )


def test_normalize_full_response():
    biz = normalize(RAW)
    assert biz.name == "Sunrise Cafe"
    assert biz.category == "cafe"
    assert biz.phone == "(415) 555-0142"
    assert biz.address == "123 Main St, San Rafael, CA 94901, USA"
    assert biz.website == "https://sunrisecafe.example"
    assert biz.hours == RAW["regularOpeningHours"]["weekdayDescriptions"]
    assert biz.rating == 4.7
    assert biz.review_count == 212
    assert biz.photos == [] and biz.services == []
    # reviews: rating >= 4 only, first 3 in API order, quotes capped at 280 chars
    assert [t.author for t in biz.testimonials] == ["Maya R.", "Devon", "Priya"]
    assert [t.rating for t in biz.testimonials] == [5, 4, 5]
    long_text = RAW["reviews"][0]["text"]["text"]
    assert len(long_text) > 280
    assert biz.testimonials[0].quote == long_text[:280]
    assert biz.testimonials[1].quote == "Cozy spot, friendly staff."


def test_normalize_empty_response():
    biz = normalize({})
    assert biz.name == "Unnamed business"
    assert biz.category == "business"
    assert biz.hours == [] and biz.testimonials == []


def test_normalize_missing_reviews_and_hours():
    biz = normalize({"displayName": {"text": "X"}, "types": ["florist"]})
    assert biz.name == "X"
    assert biz.category == "florist"  # falls back to types[0] when primaryType absent
    assert biz.testimonials == [] and biz.hours == []
