
import unittest

from src.http_app import handle_request


class TestHttpApp(unittest.TestCase):

    def test_health(self):
        status, response = handle_request("/health")
        self.assertEqual(status, 200)
        self.assertEqual(response, {"status": "ok"})

    def test_add(self):
        status, response = handle_request("/add?a=2&b=3")
        self.assertEqual(status, 200)
        self.assertEqual(response, {"result": 5})

    def test_add_decimal(self):
        status, response = handle_request("/add?a=2.5&b=3.5")
        self.assertEqual(status, 200)
        self.assertEqual(response, {"result": 6})

    def test_add_invalid_numbers(self):
        status, response = handle_request("/add?a=abc&b=3")
        self.assertEqual(status, 400)
        self.assertIn("error", response)

    def test_add_missing_parameters(self):
        status, response = handle_request("/add?a=2")
        self.assertEqual(status, 400)
        self.assertIn("error", response)

    def test_not_found(self):
        status, response = handle_request("/unknown")
        self.assertEqual(status, 404)
        self.assertIn("error", response)


if __name__ == "__main__":
    unittest.main()
