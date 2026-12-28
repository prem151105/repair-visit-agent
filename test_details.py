import json
import os
import unittest
from unittest.mock import patch
from langchain_core.runnables import RunnableLambda
from agent import extract


class DetailTests(unittest.TestCase):
    def test_samples(self):
        with open("training.jsonl", encoding="utf8") as f:
            samples = [json.loads(line) for line in f]
        self.assertEqual(len(samples), 10)
        for sample in samples:
            self.assertEqual(extract(sample["input"]).model_dump(), sample["output"])

    @patch.dict(os.environ, USE_LLM="1")
    @patch("langchain_openai.ChatOpenAI")
    def test_grounding(self, chat):
        def structured(schema):
            def respond(prompt):
                self.assertIn("Inspection costs INR 250.", prompt.to_string())
                return schema(problem="Leak", landmark="Park", slot="11", answer="INR 999")
            return RunnableLambda(respond)
        chat.return_value.with_structured_output.side_effect = structured
        with self.assertRaisesRegex(ValueError, "Unverified answer"):
            extract("Leak near Park at eleven", "inspection fee", "Inspection costs INR 250.")
