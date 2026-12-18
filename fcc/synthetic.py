"""Deterministic simulation of reports and subsequent review outcomes."""
from dataclasses import replace
from random import Random

from .models import CaseKey, Report

CANDIDATES_PER_WEEK = 740
COPIES_PER_WEEK = 130
ADDITIONAL_SOURCES_PER_WEEK = 130
ALLEGATIONS = ('Impersonation', 'Advance-fee scam', 'Fake storefront')


class SyntheticIntake:
    def __init__(self, seed: int) -> None:
        self._rng = Random(seed)

    def generate(self, week: int) -> tuple[list[Report], dict[CaseKey, bool]]:
        """Simulate underlying case facts, then partial evidence visible at intake."""
        latent = []
        reports = []
        for index in range(CANDIDATES_PER_WEEK):
            entity = f'W{week}-E{index + 1:03d}'
            allegation = self._rng.choice(ALLEGATIONS)
            concern = self._rng.random() < 0.17
            # Follow-up can validate a real concern or leave it unresolved.
            follow_up = self._rng.random() < 0.90
            latent.append(((week, entity, allegation), concern and follow_up))

            minutes = self._rng.randrange(7 * 24 * 60 - 60)
            sources = 1 + (self._rng.random() < (0.58 if concern else 0.25))
            sources += self._rng.random() < (0.26 if concern else 0.09)
            for source in range(sources):
                # A genuine lead can arrive with sparse evidence. Routine cases can look strong.
                identifier = self._rng.random() < (0.64 if concern else 0.34)
                document = self._rng.random() < (0.50 if concern else 0.20)
                reports.append(Report(week, entity, allegation, f'{entity}-S{source}',
                                f'{entity}-D{source}', minutes + source * 10,
                                int(identifier), int(document)))

        # Limit the intake to 1,000 reports including mirror copies. Keep first items
        # for every candidate, then sample corroborating items and syndicated copies.
        first = [report for report in reports if report.source_id.endswith('-S0')]
        extra = [report for report in reports if not report.source_id.endswith('-S0')]
        unique_count = CANDIDATES_PER_WEEK + ADDITIONAL_SOURCES_PER_WEEK
        originals = first + self._rng.sample(extra, unique_count - len(first))
        copies = [replace(report, received_at=report.received_at + self._rng.randrange(1, 21))
                  for report in self._rng.sample(originals, COPIES_PER_WEEK)]
        return originals + copies, dict(latent)

