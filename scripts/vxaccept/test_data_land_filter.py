import unittest
from pathlib import Path

import data_land


class ReimportAddsThroughLfs(unittest.TestCase):
    def test_reimport_add_runs_the_lfs_clean_filter(self):
        source = Path(data_land.__file__).read_text()
        self.assertIn('git(*LFS_FILTER, "add", "-A", "baselines", "results", "repo-sets")', source)
        self.assertIn("filter.lfs.clean=git-lfs clean -- %f", data_land.LFS_FILTER)
        self.assertIn("filter.lfs.required=true", data_land.LFS_FILTER)


if __name__ == "__main__":
    unittest.main()
