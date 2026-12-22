import unittest
from unittest.mock import patch

import httpx
from fastapi.testclient import TestClient
from main import app
from zoo_guide.guide import CATALOG


class GuideTests(unittest.TestCase):
    client = TestClient(app)

    def ask(self, query, **kw):
        return self.client.post("/query", json=dict(query=query, **kw)).json()

    def test_catalog(self):
        for entry in CATALOG["animals"]:
            for alias in entry["aliases"]:
                result = self.ask(alias, language="en")
                self.assertIn(entry["en"][0], result["answer"])
                self.assertIn("fictional", result["source"])
                self.assertEqual(len(result["references"]), 1)

    def test_feeding(self):
        self.assertIn("15:00", self.ask("When is feeding time for lions?")["answer"])
        self.assertIn("not published", self.ask("When do tigers eat?")["answer"])

    def test_group(self):
        self.assertEqual(len(self.ask("Which animals are in the reptile exhibit?")["references"]), 2)

    def test_unknown(self):
        self.assertFalse(self.ask("Where is the koala?")["found"])
        self.assertFalse(self.ask("dandelion")["found"])

    def test_hindi(self):
        self.assertIn("हाथी", self.ask("हाथी कहाँ है?")["answer"])
        self.assertIn("शेर", self.ask("lion", language="hi")["answer"])

    def test_external_failure(self):
        with patch.object(httpx, "AsyncClient", side_effect=httpx.ReadTimeout("timeout")):
            data = self.ask("lion", research=True)
            self.assertIn("error", data["research"])
            self.assertIn("15:00", data["answer"])

    def test_wikipedia(self):
        response = httpx.Response(200, request=httpx.Request("GET", "https://example.org"),
                                  json={"extract": "Species reference"})
        with patch.object(httpx, "AsyncClient") as client:
            client.return_value.__aenter__.return_value.get.return_value = response
            data = self.ask("lion", research=True)
            self.assertEqual(data["research"]["summary"], "Species reference")

    def test_input(self):
        for q in [" ", "z"*301]:
            self.assertEqual(self.client.post("/query", json={"query": q}).status_code, 422)

    def test_ui(self):
        self.assertIn("Zoo Guide", self.client.get("/").text)
        self.assertEqual(self.client.get("/health").status_code, 200)
