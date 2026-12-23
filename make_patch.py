"""Export source files as a patch accepted by the ALG profile."""
# Как использовать?
# python3 make_patch.py /path/to/coursework/src student.patch


import difflib
from pathlib import Path


def make_patch(source):
    source = Path(source)
    parts = []
    for path in sorted(source.rglob("*")):
        if (
            path.is_file()
            and "__pycache__" not in path.parts
            and (
                path.suffix in (".py", ".cpp", ".cc", ".cxx", ".h", ".hpp")
                or path.name == "Makefile"
            )
        ):
            text = path.read_text(encoding="utf-8").splitlines(keepends=True)
            if text and not text[-1].endswith("\n"):
                text[-1] += "\n"
            parts.extend(
                difflib.unified_diff(
                    [],
                    text,
                    fromfile="/dev/null",
                    tofile="b/src/" + path.relative_to(source).as_posix(),
                )
            )
    return "".join(parts)


if __name__ == "__main__":
    import sys

    Path(sys.argv[2]).write_text(
        make_patch(sys.argv[1]), encoding="utf-8", newline="\n"
    )