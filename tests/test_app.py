import unittest

from app import app


class TestFlaskApplication(unittest.TestCase):

    def setUp(self):
        self.originalTesting = app.testing
        app.testing = True
        self.addCleanup(setattr, app, "testing", self.originalTesting)
        self.client = app.test_client()

    def test_home_route_status_code(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)

    def test_home_route_welcome_message(self):
        response = self.client.get("/")
        self.assertIn("Welcome to Zenith!", response.get_data(as_text=True))

    def test_home_route_rejects_post(self):
        response = self.client.post("/")
        self.assertEqual(response.status_code, 405)

    def test_nonexistent_route(self):
        response = self.client.get("/nonexistent")
        self.assertEqual(response.status_code, 404)


if __name__ == "__main__":
    unittest.main()