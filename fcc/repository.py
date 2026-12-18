"""SQL-backed aggregation of source copies into review candidates."""
import sqlite3
from contextlib import closing
from dataclasses import astuple
from importlib.resources import files
from typing import Iterable

from .models import Candidate, Report


class CandidateRepository:
    def aggregate(self, reports: Iterable[Report]) -> list[Candidate]:
        with closing(sqlite3.connect(':memory:')) as db:
            db.row_factory = sqlite3.Row
            db.execute('''CREATE TABLE reports (
                report_id INTEGER PRIMARY KEY, week INTEGER, entity_id TEXT, allegation TEXT,
                source_id TEXT, evidence_id TEXT, received_at INTEGER,
                identifier_match INTEGER, supporting_record INTEGER
            )''')
            db.executemany(
                'INSERT INTO reports VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)',
                ((index, *astuple(report)) for index, report in enumerate(reports, 1)),
            )
            query = files('fcc').joinpath('triage.sql').read_text(encoding='utf-8')
            return [Candidate(**dict(row)) for row in db.execute(query)]
