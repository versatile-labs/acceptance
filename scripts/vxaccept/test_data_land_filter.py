import unittest

import data_land


class ReimportAddsThroughLfs(unittest.TestCase):
    def test_reimport_add_runs_the_lfs_clean_filter(self):
        source = open(data_land.__file__).read()
        self.assertIn('git(*LFS_FILTER, "add", "-A", "baselines", "results", "repo-sets")', source)
        self.assertIn("filter.lfs.clean=git-lfs clean -- %f", data_land.LFS_FILTER)
        self.assertIn("filter.lfs.required=true", data_land.LFS_FILTER)


if __name__ == "__main__":
    unittest.main()
