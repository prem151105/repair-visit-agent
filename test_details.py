import json
import os
import unittest
from unittest.mock import patch
from langchain_core.runnables import RunnableLambda
from agent import run, retrieve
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
                return schema(problem="Leak", landmark="Park", slot="11")
            return RunnableLambda(respond)
        chat.return_value.with_structured_output.side_effect = structured
        row = run([("09","1","Leak near Park at eleven","How much is the inspection fee?")])[0]
        self.assertEqual(row["transcript"][-1], "Inspection costs INR 250.")
        self.assertIn("Reschedule from 09", row["reason"])
        self.assertIsNone(retrieve("How much is the repair cost?"))
