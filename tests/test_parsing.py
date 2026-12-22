import json
import unittest

from membrete.parsing import parse_response


class ParsingTests(unittest.TestCase):
    def test_parses_fenced_json(self) -> None:
        payload = {
            "answers": [
                {
                    "question_id": "Q_ONE",
                    "answer": "no",
                    "confidence": 0.8,
                    "evidence": "page 1",
                    "rationale": "contradicted",
                }
            ],
            "overall_assessment": "not reliable",
        }
        parsed = parse_response(f"```json\n{json.dumps(payload)}\n```")
        self.assertIsNone(parsed.parse_error)
        self.assertEqual(parsed.answers[0].answer, "no")

    def test_malformed_response_is_recorded(self) -> None:
        parsed = parse_response("not json")
        self.assertIsNotNone(parsed.parse_error)
        self.assertEqual(parsed.answers, ())

    def test_rejects_unknown_answer(self) -> None:
        parsed = parse_response(
            json.dumps(
                {
                    "answers": [
                        {"question_id": "Q_ONE", "answer": "probably", "confidence": 1}
                    ]
                }
            )
        )
        self.assertIsNotNone(parsed.parse_error)


if __name__ == "__main__":
    unittest.main()
