import unittest

from fcc.models import Candidate, EvidenceScore, Report
from fcc.repository import CandidateRepository
from fcc.study import TriageStudy


class TriageTests(unittest.TestCase):
    def test_reprints_do_not_count_as_independent_sources(self):
        reports = [
            Report(1, 'E1', 'Fraud', 'S1', 'D1', 0, 1, 0),
            Report(1, 'E1', 'Fraud', 'S1', 'D1', 3, 1, 0),
            Report(1, 'E1', 'Fraud', 'S2', 'D2', 5, 0, 1),
            Report(1, 'E1', 'Impersonation', 'S2', 'D3', 5, 0, 0),
        ]
        fraud, impersonation = CandidateRepository().aggregate(reports)
        self.assertEqual((fraud.report_count, fraud.sources, fraud.supporting_record), (3, 2, 1))
        self.assertEqual(impersonation.allegation, 'Impersonation')

    def test_ties_are_broken_by_arrival(self):
        later = Candidate(1, 'later', 'Fraud', 2, 1, 1, 1, 0)
        earlier = Candidate(1, 'earlier', 'Fraud', 1, 1, 1, 1, 0)
        self.assertEqual(EvidenceScore(1, 1, 1).rank([later, earlier]), [earlier, later])

    def test_default_holdout_results(self):
        outcome = TriageStudy(CandidateRepository()).run()
        self.assertEqual((outcome['reports'], outcome['duplicates'], outcome['candidates']),
                         (1000, 130, 740))
        self.assertEqual(outcome['comparison'][25], {'capacity': 50, 'fifo': 9, 'ranked': 34})
        for queue in ('fifo', 'ranked'):
            counts = [point[queue] for point in outcome['comparison']]
            self.assertEqual(counts, sorted(counts))
            self.assertLessEqual(max(counts), outcome['reviewWorthy'])
