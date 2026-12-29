"""Encode two small pages, then combine them into a PDF with jbig2topdf.py."""

import shutil
import subprocess
import sys
from pathlib import Path

WIDTH, HEIGHT = 64, 48


def write_page(path, boxes):
    """Write a binary PBM page with a black 8x8 box at each (x, y)."""
    rows = [bytearray(WIDTH // 8) for _ in range(HEIGHT)]
    for x, y in boxes:
        for row in rows[y : y + 8]:
            row[x // 8] = 0xFF
    Path(path).write_bytes(b"P4\n%d %d\n" % (WIDTH, HEIGHT) + b"".join(rows))


def run(*args):
    return subprocess.run(args, check=True, stdout=subprocess.PIPE).stdout


jbig2 = shutil.which("jbig2")
assert jbig2, "jbig2 not found"
jbig2topdf = str(Path(jbig2).with_name("jbig2topdf.py"))

write_page("page1.pbm", [(8, 8), (32, 8)])
write_page("page2.pbm", [(16, 24)])

# generic region coding: a complete JBIG2 file on stdout
assert run(jbig2, "page1.pbm").startswith(b"\x97JB2\r\n\x1a\n")

# symbol coding: a symbol table and one file per page
run(jbig2, "-s", "-p", "-b", "out", "page1.pbm", "page2.pbm")
for name in ("out.sym", "out.0000", "out.0001"):
    assert Path(name).stat().st_size > 0, name

pdf = run(sys.executable, jbig2topdf, "out")
assert pdf.startswith(b"%PDF-")
assert pdf.count(b"/JBIG2Decode") == 2
assert pdf.count(b"/Width %d /Height %d" % (WIDTH, HEIGHT)) == 2
