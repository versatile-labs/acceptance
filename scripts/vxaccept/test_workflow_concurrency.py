from pathlib import Path
import re
import unittest


WORKFLOWS = Path(__file__).resolve().parents[2] / ".github/workflows"


def yaml_blocks(source, key):
    lines = (line.split(" #", 1)[0].rstrip() for line in source.splitlines())
    content = "\n".join(line for line in lines if line.strip() and not line.lstrip().startswith("#"))
    return re.findall(rf"""(?m)^( *)(?:{key}|"{key}"|'{key}'):[ \t]*(.*)((?:\n\1 +.*)*)""", content)


def concurrency_options(value, block):
    if value.startswith("{"):
        entries = (value + block).strip()[1:-1].split(",")
    elif value:
        return {"group": value}
    else:
        entries = block.splitlines()

    options = {}
    for entry in entries:
        key, separator, scalar = entry.partition(":")
        if separator:
            options[key.strip().strip("'\"")] = scalar.strip()
    return options


class WorkflowConcurrency(unittest.TestCase):
    def test_heavy_workflows_share_workflow_level_concurrency(self):
        for name in ("vxaccept.yml", "vxaccept-bench.yml", "vxtest-bench.yml", "bench-preflight-check.yml"):
            with self.subTest(workflow=name):
                workflow = (WORKFLOWS / name).read_text()
                settings = [concurrency_options(value, block)
                            for indent, value, block in yaml_blocks(workflow, "concurrency") if not indent]
                self.assertEqual(len(settings), 1)
                self.assertEqual(settings[0].get("group", "").strip("'\""), "heavy-ci")
                self.assertEqual(settings[0].get("cancel-in-progress"), "false")

    def test_reusable_workflows_do_not_take_heavy_ci_slot(self):
        for path in sorted(WORKFLOWS.iterdir()):
            if path.suffix not in (".yml", ".yaml"):
                continue
            workflow = path.read_text()
            events = (value + block for indent, value, block in yaml_blocks(workflow, "on") if not indent)
            if any(re.search(r"\bworkflow_call\b", event) for event in events):
                with self.subTest(workflow=path.name):
                    for _, value, block in yaml_blocks(workflow, "concurrency"):
                        group = concurrency_options(value, block).get("group", "").strip("'\"")
                        self.assertNotEqual(group.lower(), "heavy-ci")
