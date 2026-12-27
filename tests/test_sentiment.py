import sys
import types
import unittest

# Stub optional web dependencies when running outside a Flask virtualenv
if "flask" not in sys.modules:
    try:
        import flask  # noqa: F401
    except ImportError:
        flask_stub = types.ModuleType("flask")

        class _DummyFlask:
            def __init__(self, *args, **kwargs):
                pass

            def route(self, *args, **kwargs):
                def _decorator(fn):
                    return fn
                return _decorator

        flask_stub.Flask = _DummyFlask
        flask_stub.render_template = lambda *a, **k: ""
        flask_stub.jsonify = lambda data: data
        sys.modules["flask"] = flask_stub

if "flask_cors" not in sys.modules:
    try:
        import flask_cors  # noqa: F401
    except ImportError:
        cors_stub = types.ModuleType("flask_cors")
        cors_stub.CORS = lambda *a, **k: None
        sys.modules["flask_cors"] = cors_stub

if "dotenv" not in sys.modules:
    try:
        import dotenv  # noqa: F401
    except ImportError:
        dotenv_stub = types.ModuleType("dotenv")
        dotenv_stub.load_dotenv = lambda *a, **k: None
        sys.modules["dotenv"] = dotenv_stub

from app import analyze_sentiment_from_news, get_current_price


class TestSentimentApp(unittest.TestCase):
    def test_empty_articles_neutral_fallback(self):
        res = analyze_sentiment_from_news([])
        self.assertEqual(res, {"buy": 33, "sell": 33, "sideways": 34})

    def test_sentiment_classification(self):
        articles = [
            {"overall_sentiment_score": 0.4},
            {"overall_sentiment_score": 0.2},
            {"overall_sentiment_score": -0.5},
            {"overall_sentiment_score": 0.0},
        ]
        res = analyze_sentiment_from_news(articles)
        self.assertEqual(res["buy"], 50)
        self.assertEqual(res["sell"], 25)
        self.assertEqual(res["sideways"], 25)

    def test_simulated_price_positive(self):
        p = get_current_price("XAUUSD")
        self.assertGreater(p, 0)


if __name__ == "__main__":
    unittest.main()
