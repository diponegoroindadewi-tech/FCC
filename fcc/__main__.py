"""Command-line entry point for the FCC study."""
import argparse
import json
from pathlib import Path

from .repository import CandidateRepository
from .study import TriageStudy


def main() -> None:
    parser = argparse.ArgumentParser(description='Run the FCC fraud complaint triage study.')
    parser.add_argument('--output', type=Path, default=Path('results.json'))
    args = parser.parse_args()
    report = TriageStudy(CandidateRepository()).run()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    default_capacity = next(row for row in report['comparison'] if row['capacity'] == 50)
    print(f"50 reviews: {default_capacity['fifo']} leads in arrival order, "
          f"{default_capacity['ranked']} with evidence ranking. Results: {args.output}")


if __name__ == '__main__':
    main()
