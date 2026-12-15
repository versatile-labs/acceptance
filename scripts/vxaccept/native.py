import hashlib
import os
from pathlib import Path
import stat
import subprocess


def file_lines(directory):
    for path in directory.iterdir():
        mode = path.lstat().st_mode
        if stat.S_ISLNK(mode):
            yield f"{path} -> {os.readlink(path)}"
        elif stat.S_ISDIR(mode):
            yield from file_lines(path)
        elif stat.S_ISREG(mode):
            with path.open("rb") as stream:
                size = os.fstat(stream.fileno()).st_size
                digest = hashlib.file_digest(stream, "sha256").hexdigest()
            yield f"{path} {size} {digest}"


def fingerprint(root=Path("/usr/local")):
    try:
        packages = subprocess.check_output(
            ["dpkg-query", "-W", "-f", r"${db:Status-Abbrev}|${Package} ${Architecture} ${Version}\n"],
            text=True, timeout=30)
        lines = []
        for record in packages.splitlines():
            status, _, line = record.partition("|")
            if len(status) < 2 or status[1] != "i":
                continue
            name = line.split(" ", 1)[0]
            if name.endswith("-dev") or name in ("libc6", "pkg-config") or name.startswith(
                    ("gcc", "g++", "cpp", "binutils", "pkgconf", "clang", "llvm")):
                lines.append(line)
        if not lines:
            return ""

        files = []
        for directory in ("include", "lib/pkgconfig", "share/pkgconfig"):
            base = root / directory
            try:
                base.stat()
            except FileNotFoundError:
                continue
            files.extend(file_lines(base))
        arch = subprocess.check_output(["uname", "-m"], text=True, timeout=5).strip()
        if not arch:
            return ""
        data = "\n".join([*sorted(lines), *sorted(files), arch, ""])
        return hashlib.sha256(data.encode()).hexdigest()
    except (OSError, ValueError, subprocess.SubprocessError):
        return ""


if __name__ == "__main__":
    print(fingerprint())
