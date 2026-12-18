import unittest
from app import parse, Report, ValidationError


class Tests(unittest.TestCase):
    def test_bug(self):
        r = parse("  Android crashes\non login! Error 503 ASAP")
        self.assertEqual((r.type,r.category,r.platform,r.error_code,r.priority),
                         ("bug","authentication","Android","503","high"))

    def test_complaint(self):
        self.assertEqual(parse("charged twice!").type, "complaint")

    def test_unknown(self):
        self.assertIsNone(parse("hello").platform)
        self.assertEqual(parse("hello").type, "unknown")

    def test_limits(self):
        for x in ["  ", "x"*5001, 5]:
            self.assertRaises(ValidationError, parse, x)

    def test_schema(self):
        for change in [dict(extra=True),dict(priority="extreme"),dict(error_code=500)]:
            self.assertRaises(ValidationError, Report.model_validate,
                              parse("hello").model_dump() | change)
