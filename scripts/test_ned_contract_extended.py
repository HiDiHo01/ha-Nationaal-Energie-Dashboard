"""Exercise the extended contract matrix using synthetic offline responses."""

import io
import json
import os
import unittest
from contextlib import redirect_stderr, redirect_stdout
from datetime import date, datetime, timedelta
from unittest.mock import patch

from scripts import ned_contract_extended as extended
from scripts.ned_contract_probe import ProbeError


class ExtendedTests(unittest.TestCase):
    """Verify scope, record coverage, pagination and redacted failures."""

    @staticmethod
    def _response(query: extended.Query, page: int = 1) -> dict[str, object]:
        """Create synthetic records with documented IRIs and known intervals."""
        intervals = query.intervals()
        records = [
            {
                **{
                    field: f"/v1/{extended.RESOURCE_NAMES[field]}/{value}"
                    for field, value in query.dimensions().items()
                },
                "id": index,
                "validfrom": start.isoformat(),
                "validto": end.isoformat(),
                "lastupdate": end.isoformat(),
                "capacity": "12345.67",
                "volume": 0,
                "emission": None,
                "percentage": 0.5,
                "unknown": "synthetic-private",
            }
            for index, (start, end) in enumerate(intervals)
        ]
        return {
            "hydra:member": records[
                (page - 1) * query.page_size : page * query.page_size
            ],
            "hydra:totalItems": len(intervals),
            "hydra:view": {"hydra:next": query.path(2)}
            if page == 1 and query.page_size == 48
            else {},
        }

    def test_suite(self) -> None:
        """Constrain total requests and cover all national P0 combinations."""
        suite = extended.build_suite(date(2026, 11, 24))
        self.assertEqual(len(suite), 17)
        self.assertEqual(sum(2 if q.page_size == 48 else 1 for q in suite), 18)
        self.assertEqual(
            {(q.type_id, q.classification) for q in suite[:10]},
            {(type_id, kind) for type_id in extended.DATASETS for kind in (1, 2)},
        )
        self.assertEqual(
            [len(q.intervals()) for q in suite[11:]], [92, 100, 96, 1, 1, 1]
        )
        self.assertTrue(
            all(q.dimensions()["activity"] == 2 for q in suite if q.type_id == 59)
        )
        with self.assertRaises(ProbeError):
            extended.Query(type_id=999, classification=2, day=date(2026, 11, 22))
        with self.assertRaises(ProbeError):
            suite[0].path(2)

    def test_all_observations(self) -> None:
        """Accept all synthetic valid pages without logging raw source values."""
        suite = extended.build_suite(date(2026, 11, 24))
        responses = [
            json.dumps(self._response(query, page)).encode()
            for query in suite
            for page in range(1, 3 if query.page_size == 48 else 2)
        ]
        with (
            patch.object(extended, "fetch_body", side_effect=responses) as fetch,
            redirect_stdout(io.StringIO()) as output,
        ):
            self.assertTrue(
                all(extended.observe("synthetic", query) for query in suite)
            )
            self.assertEqual(fetch.call_count, 18)
            self.assertNotIn("12345.67", output.getvalue())
            self.assertNotIn("synthetic-private", output.getvalue())
            self.assertIn('"missing": 96', output.getvalue())
            self.assertIn('"null": 96', output.getvalue())

    def test_unsafe_next(self) -> None:
        """Refuse altered filters, hosts and pagination before the next request."""
        query = extended.Query(
            type_id=2, classification=2, day=date(2026, 11, 22), page_size=48
        )
        for link in (
            "https://example.org" + query.path(2),
            query.path(2).replace("type=2", "type=59"),
            query.path(1),
            query.path(2) + "&page=2",
            query.path(2) + "#fragment",
        ):
            document = self._response(query)
            document["hydra:view"] = {"hydra:next": link}
            with (
                self.subTest(link=link),
                patch.object(
                    extended, "fetch_body", return_value=json.dumps(document).encode()
                ) as fetch,
                redirect_stdout(io.StringIO()),
                self.assertRaises(ProbeError),
            ):
                extended.observe("synthetic", query)
            self.assertEqual(fetch.call_count, 1)

    def test_invalid_records(self) -> None:
        """Reject invalid dimensions, timestamps, booleans and nonfinite metrics."""
        query = extended.Query(type_id=2, classification=2, day=date(2026, 11, 22))
        for field, value in (
            ("type", "/v1/types/1"),
            ("granularitytimezone", "https://example.org/synthetic-private"),
            ("validfrom", "2026-11-22T00:00:00"),
            ("validto", "2026-11-21T00:00:00+00:00"),
            ("capacity", True),
            ("capacity", "NaN"),
            ("capacity", "invalid"),
            ("capacity", float("inf")),
            ("percentage", -0.01),
            ("percentage", 1.01),
            ("percentage", True),
            ("percentage", float("nan")),
        ):
            document = self._response(query)
            records = document["hydra:member"]
            if not isinstance(records, list):
                self.fail("Synthetic records missing")
            records[0][field] = value
            with (
                self.subTest(field=field, value=value),
                patch.object(
                    extended, "fetch_body", return_value=json.dumps(document).encode()
                ),
                redirect_stdout(io.StringIO()),
                self.assertRaises(ProbeError),
            ):
                extended.observe("synthetic", query)

    def test_incomplete_coverage(self) -> None:
        """Do not treat duplicated intervals as complete coverage."""
        query = extended.Query(type_id=2, classification=2, day=date(2026, 11, 22))
        document = self._response(query)
        records = document["hydra:member"]
        if not isinstance(records, list):
            self.fail("Synthetic records missing")
        records[1] = records[0]
        with (
            patch.object(
                extended, "fetch_body", return_value=json.dumps(document).encode()
            ),
            redirect_stdout(io.StringIO()),
        ):
            self.assertFalse(extended.observe("synthetic", query))

    def test_percentage_bounds_and_missing(self) -> None:
        """Accept both fraction endpoints and distinguish null from missing."""
        records: list[dict[str, object]] = [
            {"percentage": 0},
            {"percentage": 0.25},
            {"percentage": 1},
            {"percentage": None},
            {},
        ]
        counts = extended._metric_counts(records)  # pylint: disable=protected-access
        self.assertEqual(
            counts["percentage"],
            {"missing": 1, "null": 1, "zero": 1, "negative": 0, "above_one": 0},
        )

    def test_confirmed_calendar_boundaries(self) -> None:
        """Check exact UTC endpoints, contiguous quarters and DST day lengths."""
        for day, lower, upper, count in (
            (date(2026, 3, 29), "2026-03-28T23:00Z", "2026-03-29T22:00Z", 92),
            (date(2026, 12, 7), "2026-12-06T23:00Z", "2026-12-07T23:00Z", 96),
            (date(2026, 10, 25), "2026-10-24T22:00Z", "2026-10-25T23:00Z", 100),
        ):
            with self.subTest(day=day):
                query = extended.Query(
                    type_id=2, classification=2, day=day, timezone_id=1
                )
                intervals = query.intervals()
                self.assertEqual(len(intervals), count)
                self.assertEqual(intervals[0][0], datetime.fromisoformat(lower))
                self.assertEqual(intervals[-1][1], datetime.fromisoformat(upper))
                self.assertTrue(
                    all(
                        end == next_start
                        for (_, end), (next_start, _) in zip(
                            intervals[:-1], intervals[1:], strict=True
                        )
                    )
                )

    def test_timezone_scope(self) -> None:
        """Select only the six fixed timezone scenarios and reject unknown scopes."""
        today = date(2026, 11, 24)
        self.assertEqual(
            extended.select_suite(today, "timezone"), extended.build_suite(today)[-6:]
        )
        with self.assertRaises(ProbeError):
            extended.select_suite(today, "unapproved")

    def test_timezone_mismatch(self) -> None:
        """Report known response timezone IDs separately from interval coverage."""
        query = extended.Query(
            type_id=2, classification=2, day=date(2026, 3, 29), timezone_id=1
        )
        document = self._response(query)
        records = document["hydra:member"]
        if not isinstance(records, list):
            self.fail("Synthetic records missing")
        for record in records:
            record["granularitytimezone"] = "/v1/granularity_time_zones/0"
        with (
            patch.object(
                extended, "fetch_body", return_value=json.dumps(document).encode()
            ),
            redirect_stdout(io.StringIO()) as output,
        ):
            self.assertFalse(extended.observe("synthetic", query))
            self.assertIn('"coverage_complete": true', output.getvalue())
            self.assertIn('"response_timezone_ids": [0]', output.getvalue())
            self.assertIn('"timezone_matches_request": false', output.getvalue())

    def test_daily_scope(self) -> None:
        """Repeat exactly the two disputed historical day queries."""
        suite = extended.select_suite(date(2027, 1, 1), "daily")
        self.assertEqual(len(suite), 2)
        self.assertEqual(
            [q.day for q in suite], [date(2026, 10, 25), date(2026, 11, 22)]
        )
        self.assertEqual([q.timezone_id for q in suite], [1, 0])
        self.assertTrue(all(q.type_id == 2 and q.granularity == 6 for q in suite))
        self.assertTrue(all(q.classification == 2 for q in suite))
        for query, hours in zip(suite, (25, 24), strict=True):
            start, end = query.intervals()[0]
            self.assertEqual(end - start, timedelta(hours=hours))

    def test_daily_boundary_offsets(self) -> None:
        """Distinguish wrong boundaries from a wrong interval duration."""
        query = extended.select_suite(date(2026, 11, 24), "daily")[0]
        expected_start, expected_end = query.intervals()[0]
        cases = (
            (0, 0, 90000, True),
            (0, -3600, 86400, False),
            (3600, 3600, 90000, False),
        )
        for start_offset, end_offset, duration, valid in cases:
            document = self._response(query)
            records = document["hydra:member"]
            if not isinstance(records, list):
                self.fail("Synthetic records missing")
            records[0]["validfrom"] = (
                expected_start + timedelta(seconds=start_offset)
            ).isoformat()
            records[0]["validto"] = (
                expected_end + timedelta(seconds=end_offset)
            ).isoformat()
            with (
                self.subTest(start=start_offset, end=end_offset),
                patch.object(
                    extended, "fetch_body", return_value=json.dumps(document).encode()
                ),
                redirect_stdout(io.StringIO()) as output,
            ):
                self.assertEqual(extended.observe("synthetic", query), valid)
                summary = json.loads(output.getvalue().splitlines()[-1])
                self.assertEqual(summary["expected_duration_seconds"], 90000)
                self.assertEqual(summary["observed_duration_seconds"], duration)
                self.assertEqual(summary["start_offset_seconds"], start_offset)
                self.assertEqual(summary["end_offset_seconds"], end_offset)
                self.assertNotIn(records[0]["validfrom"], output.getvalue())
                self.assertNotIn(records[0]["validto"], output.getvalue())

    def test_daily_utc_and_empty(self) -> None:
        """Compare a UTC daily record against 24 hours; reject missing evidence."""
        query = extended.select_suite(date(2026, 11, 24), "daily")[1]
        document = self._response(query)
        for empty in (False, True):
            if empty:
                document["hydra:member"] = []
                document["hydra:totalItems"] = 0
            with (
                self.subTest(empty=empty),
                patch.object(
                    extended, "fetch_body", return_value=json.dumps(document).encode()
                ),
                redirect_stdout(io.StringIO()) as output,
            ):
                self.assertEqual(extended.observe("synthetic", query), not empty)
                summary = json.loads(output.getvalue().splitlines()[-1])
                self.assertEqual(summary["expected_duration_seconds"], 86400)
                self.assertEqual(
                    summary["observed_duration_seconds"], None if empty else 86400
                )
                self.assertEqual(summary["start_offset_seconds"], None if empty else 0)
                self.assertEqual(summary["end_offset_seconds"], None if empty else 0)

    def test_semantics_scope(self) -> None:
        """Select six national UTC quarters without repeating daily probes."""
        suite = extended.select_suite(date(2026, 11, 24), "semantics")
        self.assertEqual(len(suite), 6)
        self.assertEqual([query.type_id for query in suite], [1, 2, 51, 27, 59, 27])
        self.assertEqual([query.classification for query in suite], [2] * 5 + [1])
        self.assertEqual([query.day for query in suite[:5]], [date(2026, 11, 22)] * 5)
        self.assertEqual(suite[-1].day, date(2026, 11, 25))
        self.assertTrue(
            all(
                query.inspect_semantics
                and query.granularity == 4
                and query.timezone_id == 0
                and query.page_size == 100
                for query in suite
            )
        )

    def test_semantic_counts(self) -> None:
        """Distinguish unit hypotheses, missing data and diagnostic tolerances."""
        query = extended.select_suite(date(2026, 11, 24), "semantics")[3]
        records: list[dict[str, object]] = [
            {"capacity": 4000, "volume": 1000, "emissionfactor": 0.2, "emission": 200},
            {"capacity": 4002, "volume": 1000, "emissionfactor": 0.2, "emission": 0.2},
            {"capacity": 4004, "volume": 1000, "emissionfactor": 0.2, "emission": 25},
            {"capacity": 0, "volume": 0, "emissionfactor": 0.2, "emission": 0},
            {"capacity": None, "volume": 1000},
            {"volume": 1000, "emissionfactor": 0, "emission": 0},
            {"volume": 1000, "emissionfactor": 0, "emission": 10},
            {"volume": 1000, "emissionfactor": None, "emission": 0},
        ]
        self.assertEqual(
            extended._semantic_counts(records, query),  # pylint: disable=protected-access
            {
                "capacity_relation": {
                    "exact": 2,
                    "within_3_kw": 1,
                    "outside_3_kw": 1,
                    "unavailable": 4,
                },
                "emission_unit_hypothesis": {
                    "kg_within_1_percent": 1,
                    "tonne_within_1_percent": 1,
                    "neither": 1,
                    "nonpositive": 1,
                    "zero_factor_zero_emission": 1,
                    "zero_factor_nonzero_emission": 1,
                    "unavailable": 2,
                },
            },
        )

    def test_semantics_redaction(self) -> None:
        """Report category counts without exposing synthetic source values."""
        query = extended.select_suite(date(2026, 11, 24), "semantics")[0]
        document = self._response(query)
        with (
            patch.object(
                extended, "fetch_body", return_value=json.dumps(document).encode()
            ) as fetch,
            redirect_stdout(io.StringIO()) as output,
        ):
            self.assertTrue(extended.observe("synthetic", query))
            self.assertEqual(fetch.call_count, 1)
            summary = json.loads(output.getvalue().splitlines()[1])
            self.assertEqual(
                summary["semantic_counts"]["capacity_relation"]["outside_3_kw"], 96
            )
            self.assertNotIn("emission_unit_hypothesis", summary["semantic_counts"])
            self.assertNotIn("12345.67", output.getvalue())
            self.assertNotIn("synthetic-private", output.getvalue())

    def test_main(self) -> None:
        """Enforce opt-in key injection, request budget and sanitized errors."""
        with (
            patch.dict(os.environ, {"NED_API_KEY": "", "NED_CONTRACT_SCOPE": "full"}),
            patch.object(extended, "observe") as observe,
            redirect_stderr(io.StringIO()) as errors,
            redirect_stdout(io.StringIO()),
        ):
            self.assertEqual(extended.main(), 1)
            observe.assert_not_called()
            os.environ["NED_API_KEY"] = "synthetic"
            observe.return_value = True
            self.assertEqual(extended.main(), 0)
            self.assertEqual(observe.call_count, 17)
            observe.reset_mock()
            observe.side_effect = OSError("synthetic-private")
            self.assertEqual(extended.main(), 1)
            self.assertEqual(observe.call_count, 1)
            self.assertNotIn("synthetic-private", errors.getvalue())
            observe.reset_mock()
            observe.side_effect = [False, True, True, True, True, True]
            os.environ["NED_CONTRACT_SCOPE"] = "timezone"
            self.assertEqual(extended.main(), 1)
            self.assertEqual(observe.call_count, 6)
            observe.reset_mock()
            observe.side_effect = [False, True]
            os.environ["NED_CONTRACT_SCOPE"] = "daily"
            self.assertEqual(extended.main(), 1)
            self.assertEqual(observe.call_count, 2)
            observe.reset_mock()
            observe.side_effect = None
            observe.return_value = True
            os.environ["NED_CONTRACT_SCOPE"] = "semantics"
            self.assertEqual(extended.main(), 0)
            self.assertEqual(observe.call_count, 6)
