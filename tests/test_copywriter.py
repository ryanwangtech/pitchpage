from pitchpage.copywriter import claude_copy, template_copy
from pitchpage.model import Business


def test_template_copy_cafe_exact(biz_cafe):
    copy = template_copy(biz_cafe)
    assert copy.headline == "Sunrise Cafe — worth the trip"
    assert copy.tagline == "Fresh, local, and made with care. Come hungry."
    assert copy.blurbs == {
        "Espresso Bar": (
            "Our Espresso Bar keeps regulars coming back — try it once and you'll see why."
        ),
        "Weekend Brunch": "House-made Weekend Brunch, done right every single day.",
        "Catering": "Ask about our Catering — a neighborhood favorite.",
    }


def test_template_copy_is_deterministic(biz_cafe):
    assert template_copy(biz_cafe) == template_copy(biz_cafe)


def test_plumber_hits_trades_bucket(biz_plumber):
    copy = template_copy(biz_plumber)
    assert copy.headline == "Reyes Plumbing Co gets it done right"
    assert "Licensed, insured" in copy.tagline


def test_unknown_category_hits_default_bucket():
    biz = Business(name="Acme Widgets", category="widget_factory")
    copy = template_copy(biz)
    assert copy.headline == "Welcome to Acme Widgets"
    assert copy.tagline == "Proudly serving the neighborhood."


class _StubMessage:
    def __init__(self, text):
        self.content = [type("Block", (), {"text": text})()]


class _StubClient:
    def __init__(self, text=None, exc=None):
        self._text, self._exc = text, exc
        self.messages = self

    def create(self, **kwargs):
        if self._exc:
            raise self._exc
        return _StubMessage(self._text)


def test_claude_copy_parses_stub_json(biz_cafe):
    canned = '{"headline": "H", "tagline": "T", "blurbs": {"Catering": "B"}}'
    copy = claude_copy(biz_cafe, client=_StubClient(text=canned))
    assert (copy.headline, copy.tagline) == ("H", "T")
    assert copy.blurbs == {"Catering": "B"}


def test_claude_copy_strips_markdown_fences(biz_cafe):
    canned = '```json\n{"headline": "H", "tagline": "T", "blurbs": {}}\n```'
    copy = claude_copy(biz_cafe, client=_StubClient(text=canned))
    assert copy.headline == "H"


def test_claude_copy_falls_back_on_error(biz_cafe, capsys):
    copy = claude_copy(biz_cafe, client=_StubClient(exc=RuntimeError("api down")))
    assert copy == template_copy(biz_cafe)
    assert "using templates" in capsys.readouterr().err
