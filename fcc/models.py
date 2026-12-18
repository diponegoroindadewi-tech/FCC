"""Domain records for fraud complaint triage."""
from dataclasses import dataclass

CaseKey = tuple[int, str, str]


@dataclass(frozen=True)
class Report:
    week: int
    entity_id: str
    allegation: str
    source_id: str
    evidence_id: str
    received_at: int
    identifier_match: int
    supporting_record: int


@dataclass(frozen=True)
class Candidate:
    week: int
    entity_id: str
    allegation: str
    first_seen: int
    report_count: int
    sources: int
    identifier_match: int
    supporting_record: int

    @property
    def key(self) -> CaseKey:
        return self.week, self.entity_id, self.allegation


@dataclass(frozen=True)
class EvidenceScore:
    identifier_weight: int
    record_weight: int
    corroboration_weight: int

    @property
    def weights(self) -> tuple[int, int, int]:
        return self.identifier_weight, self.record_weight, self.corroboration_weight

    def score(self, case: Candidate) -> int:
        return (
            self.identifier_weight * case.identifier_match
            + self.record_weight * case.supporting_record
            + self.corroboration_weight * min(case.sources - 1, 2)
        )

    def rank(self, candidates: list[Candidate]) -> list[Candidate]:
        return sorted(candidates, key=lambda case: (
            -self.score(case), case.first_seen, case.entity_id, case.allegation
        ))
