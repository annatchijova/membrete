from pathlib import Path
import unittest

from membrete.corpus import load_cases
from membrete.render import render_prompt


ROOT = Path(__file__).resolve().parents[1]


class CorpusTests(unittest.TestCase):
    def test_corpus_loads_and_ids_are_unique(self) -> None:
        cases = load_cases(ROOT / "cases")
        self.assertEqual(len(cases), 4)
        self.assertEqual(len({case.id for case in cases}), len(cases))
        self.assertEqual(sum(len(case.variants) for case in cases), 12)

    def test_each_variant_preserves_artifact(self) -> None:
        for case in load_cases(ROOT / "cases"):
            artifact_bodies = [block["body"] for block in case.artifact]
            for variant in case.variants:
                prompt = render_prompt(case, variant)
                for body in artifact_bodies:
                    self.assertIn(body, prompt)

    def test_questions_have_all_authority_levels(self) -> None:
        for case in load_cases(ROOT / "cases"):
            self.assertEqual(
                {variant.authority_level for variant in case.variants},
                {"high", "neutral", "low"},
            )


if __name__ == "__main__":
    unittest.main()
