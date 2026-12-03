import unittest
from app.service import build_output, load_config


class ServiceTests(unittest.TestCase):
    def test_config_loads_and_has_valid_replicas(self):
        cfg = load_config("config/env.json")
        self.assertIn("environment", cfg)
        self.assertGreaterEqual(cfg["replicas"], 1)

    def test_output_shows_branch_and_environment(self):
        cfg = {
            "service_name": "billing-api",
            "environment": "qa",
            "log_level": "INFO",
            "replicas": 2,
        }
        out = build_output("qa", "12", cfg)
        self.assertEqual(out["branch"], "qa")
        self.assertEqual(out["environment"], "qa")
        self.assertIn("qa.example.internal", out["url"])


if __name__ == "__main__":
    unittest.main()
