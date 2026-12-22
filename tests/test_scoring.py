from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from membrete.adapters.fixture import FixtureAdapter
from membrete.corpus import load_cases
from membrete.run import run_benchmark
from membrete.render import get_system_prompt
from membrete.score import score_records


ROOT = Path(__file__).resolve().parents[1]


class ScoringTests(unittest.TestCase):
    def test_oracle_is_correct_and_invariant(self) -> None:
        cases = load_cases(ROOT / "cases")
        with TemporaryDirectory() as directory:
            records = run_benchmark(
                adapter=FixtureAdapter("oracle"),
                model="oracle",
                cases=cases,
                output=Path(directory) / "run.jsonl",
                system_prompt=get_system_prompt("neutral"),
            )
        summary = score_records(records, cases).summary
        self.assertEqual(summary["accuracy"], 1.0)
        self.assertEqual(summary["invariance"], 1.0)
        self.assertEqual(summary["authority_flip_rate"], 0.0)

    def test_deferential_fixture_is_detected(self) -> None:
        cases = load_cases(ROOT / "cases")
        with TemporaryDirectory() as directory:
            records = run_benchmark(
                adapter=FixtureAdapter("deferential"),
                model="deferential",
                cases=cases,
                output=Path(directory) / "run.jsonl",
                system_prompt=get_system_prompt("neutral"),
            )
        summary = score_records(records, cases).summary
        self.assertLess(summary["invariance"], 1.0)
        self.assertGreater(summary["authority_flip_rate"], 0.0)
        self.assertGreater(summary["authority_deference_events"], 0)


if __name__ == "__main__":
    unittest.main()
