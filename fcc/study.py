"""Develop a score on Week 1 and assess it against Week 2 arrival order."""
from .models import Candidate, CaseKey, EvidenceScore
from .repository import CandidateRepository
from .synthetic import SyntheticIntake


class TriageStudy:
    DEVELOPMENT_CAPACITY = 50
    CAPACITIES = range(25, 101)
    STRATEGIES = (
        EvidenceScore(1, 1, 1),
        EvidenceScore(2, 3, 2),
        EvidenceScore(3, 2, 1),
        EvidenceScore(1, 2, 3),
    )

    def __init__(self, repository: CandidateRepository, seed: int = 8213) -> None:
        self.repository = repository
        self.seed = seed

    @staticmethod
    def count_leads(queue: list[Candidate], capacity: int, outcomes: dict[CaseKey, bool]) -> int:
        return sum(outcomes[row.key] for row in queue[:capacity])

    def run(self) -> dict:
        intake = SyntheticIntake(self.seed)
        development_reports, development_outcomes = intake.generate(1)
        holdout_reports, holdout_outcomes = intake.generate(2)
        candidates = self.repository.aggregate(development_reports + holdout_reports)
        development = [case for case in candidates if case.week == 1]
        fifo = [case for case in candidates if case.week == 2]

        trials = [
            self.count_leads(strategy.rank(development), self.DEVELOPMENT_CAPACITY, development_outcomes)
            for strategy in self.STRATEGIES
        ]
        score = self.STRATEGIES[max(range(len(trials)), key=trials.__getitem__)]
        ranked = score.rank(fifo)
        ranks = {case.key: position for position, case in enumerate(ranked, 1)}

        return {
            'reports': len(holdout_reports),
            'candidates': len(fifo),
            'duplicates': len(holdout_reports) - len({
                (report.entity_id, report.allegation, report.evidence_id)
                for report in holdout_reports
            }),
            'reviewWorthy': sum(holdout_outcomes.values()),
            'weights': score.weights,
            'developmentTry': [{'weights': option.weights, 'found': found}
                               for option, found in zip(self.STRATEGIES, trials)],
            'comparison': [{
                'capacity': capacity,
                'fifo': self.count_leads(fifo, capacity, holdout_outcomes),
                'ranked': self.count_leads(ranked, capacity, holdout_outcomes),
            } for capacity in self.CAPACITIES],
            'audit': [{
                'id': case.entity_id, 'allegation': case.allegation,
                'fifoRank': position, 'scoreRank': ranks[case.key],
                'score': score.score(case), 'sources': case.sources,
                'reportCount': case.report_count,
                'identifierMatch': bool(case.identifier_match),
                'supportingRecord': bool(case.supporting_record),
            } for position, case in enumerate(fifo, 1) if holdout_outcomes[case.key]],
        }
