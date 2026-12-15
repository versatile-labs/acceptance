import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import native


class Native(unittest.TestCase):
    def test_native_package_filter_files_and_architecture(self):
        names = "libz-dev libc6 gcc-15 g++ binutils-x pkgconf pkg-config clang-19 llvm-18".split()
        packages = [f"{name} amd64 1" for name in names]
        with TemporaryDirectory() as tmp, patch("native.subprocess.check_output") as query:
            root = Path(tmp)
            files = []
            for path in ("include/sub/header.h", "lib/pkgconfig/lib.pc", "share/pkgconfig/shared.pc"):
                file = root / path
                file.parent.mkdir(parents=True)
                file.write_bytes(b"abc")
                files.append(f"{file} 3 {hashlib.sha256(b'abc').hexdigest()}")
            expected = "\n".join([*sorted(packages), *sorted(files), "x86_64", ""])
            query.side_effect = ["\n".join([*(f"ii |{p}" for p in reversed(packages)), "ii |vim amd64 1",
                                            "rc |libold-dev amd64 2", "un |libgone-dev amd64 ",
                                            "iU |libhalf-dev amd64 3"]), "x86_64\n"]
            self.assertEqual(native.fingerprint(root), hashlib.sha256(expected.encode()).hexdigest())
            self.assertEqual(query.call_args_list[0].args[0], ["dpkg-query", "-W", "-f", r"${db:Status-Abbrev}|${Package} ${Architecture} ${Version}\n"])
            self.assertEqual(query.call_args_list[1].args[0], ["uname", "-m"])

    def test_held_and_reinstall_packages_count_as_installed(self):
        def run(version):
            with TemporaryDirectory() as tmp, patch("native.subprocess.check_output") as query:
                query.side_effect = [f"hi |libssl-dev amd64 {version}\nri |cpp-15 amd64 1\nii |libc6 amd64 1", "x86_64\n"]
                return native.fingerprint(Path(tmp))
        self.assertNotEqual(run("3.0.1"), run("3.0.2"))

    def test_symlinks_are_recorded_not_followed(self):
        with TemporaryDirectory() as tmp:
            include = Path(tmp) / "include"
            include.mkdir()
            (include / "loop").symlink_to(include)
            self.assertEqual(list(native.file_lines(include)), [f"{include / 'loop'} -> {include}"])

    def test_missing_dpkg_disables_lookup(self):
        with patch("native.subprocess.check_output", side_effect=FileNotFoundError):
            self.assertEqual(native.fingerprint(), "")
