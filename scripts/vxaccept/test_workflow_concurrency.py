from pathlib import Path
import re
import unittest


WORKFLOWS = Path(__file__).resolve().parents[2] / ".github/workflows"


class WorkflowConcurrency(unittest.TestCase):
    def test_heavy_workflows_share_workflow_level_concurrency(self):
        for name in ("vxaccept.yml", "vxaccept-bench.yml", "vxtest-bench.yml"):
            with self.subTest(workflow=name):
                workflow = (WORKFLOWS / name).read_text()
                self.assertRegex(
                    workflow,
                    r"(?m)^concurrency: \{group: heavy-ci, cancel-in-progress: false\}$",
                )

    def test_reusable_workflows_do_not_take_heavy_ci_slot(self):
        for path in sorted(WORKFLOWS.iterdir()):
            if path.suffix not in (".yml", ".yaml"):
                continue
            workflow = path.read_text()
            events = re.search(r"(?m)^on:.*(?:\n[ \t]+.*)*", workflow)
            if events and re.search(r"\bworkflow_call\b", events[0]):
                with self.subTest(workflow=path.name):
                    for _, setting in re.findall(r"(?m)^( *)concurrency:(.*(?:\n\1 +.*)*)", workflow):
                        self.assertNotRegex(setting, r"(?i)\bheavy-ci\b")
