from types import SimpleNamespace
import unittest
from unittest import mock

import data_land


class CoverageFetchesLfs(unittest.TestCase):
    def test_findings_fetch_the_source_lfs_objects_before_reading(self):
        calls = []
        unit = SimpleNamespace(head="abc123")
        with mock.patch.object(data_land.subprocess, "run", side_effect=lambda argv, **kw: calls.append(argv)), \
                mock.patch.object(data_land, "measurement", side_effect=lambda rev, path, decode: calls.append(("read", rev)) or {}), \
                mock.patch.object(data_land.runpy, "run_path", return_value={"decode_findings": None}):
            data_land.check_coverage(unit, ["baselines/x/findings/o__n.json.gz"], "tree")
        self.assertEqual(calls[0], ["git", "lfs", "fetch", "--include=baselines/x/findings/o__n.json.gz", "--exclude=", "origin", "abc123"])
        self.assertEqual(calls[1], ("read", "abc123"))

    def test_timings_alone_fetch_nothing(self):
        with mock.patch.object(data_land.subprocess, "run") as run, \
                mock.patch.object(data_land, "measurement", return_value=[]):
            data_land.check_coverage(SimpleNamespace(head="abc123"), ["baselines/x/timings/1.jsonl"], "tree")
        run.assert_not_called()


if __name__ == "__main__":
    unittest.main()
