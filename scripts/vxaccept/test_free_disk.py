import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest


class FreeDisk(unittest.TestCase):
    def test_cleanup_only_below_threshold(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "df").write_text("""#!/bin/sh
case "$*" in
  "--output=avail -BG /") echo Avail; echo "  ${SPACE}G";;
  "-h /") echo "disk report";;
  *) exit 1;;
esac
""")
            (root / "sudo").write_text('#!/bin/sh\necho "sudo $*"\n')
            for stub in root.iterdir():
                stub.chmod(0o755)
            for space, minimum, cleanup in ((39, "", True), (40, "", False), (86, "", False), (40, "41", True), ("?", "", True)):
                with self.subTest(space=space, minimum=minimum):
                    env = dict(PATH=tmp + ":" + os.environ["PATH"], SPACE=str(space), FREE_DISK_MIN_GB=minimum)
                    result = subprocess.run([Path(__file__).resolve().parents[1] / "free-disk.sh"],
                                            env=env, capture_output=True, text=True, check=True)
                    self.assertEqual("sudo rm -rf /usr/share/dotnet" in result.stdout, cleanup)
                    self.assertIn("removing" if cleanup else "skipping", result.stdout)
                    self.assertIn("disk report", result.stdout)
