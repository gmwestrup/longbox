#!/usr/bin/env python3
"""Smoke tests for Longbox. Plain asserts, no pytest needed.

Run from the repository root:

    python tests/test_smoke.py

Needs flask and pillow installed (pip install -r requirements.txt).
"""
import importlib.util
import io
import os
import py_compile
import re
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCKER_SRC = ROOT / "docker" / "longbox.py"
WINDOWS_SRC = ROOT / "windows" / "Longbox.pyw"

# Longbox creates its data folder at import time, so point it at a scratch
# folder BEFORE importing it. Nothing is written outside this folder.
SCRATCH = tempfile.mkdtemp(prefix="longbox-test-")
os.environ["LONGBOX_DATA"] = SCRATCH
os.environ.pop("LONGBOX_DOCKER", None)

passed = 0


def check(cond, label):
    global passed
    assert cond, "FAILED: " + label
    passed += 1
    print("  ok  " + label)


def load_longbox():
    spec = importlib.util.spec_from_file_location("longbox_under_test", DOCKER_SRC)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def make_cbz(path, pages):
    """Write a small CBZ whose pages are tiny real PNGs. pages: list of names."""
    from PIL import Image
    with zipfile.ZipFile(path, "w") as zf:
        for i, name in enumerate(pages):
            buf = io.BytesIO()
            Image.new("RGB", (40, 60), (10 * i % 255, 80, 120)).save(buf, "PNG")
            zf.writestr(name, buf.getvalue())


def main():
    lb = load_longbox()

    print("Layout")
    check(DOCKER_SRC.is_file(), "docker/longbox.py exists")
    check(WINDOWS_SRC.is_file(), "windows/Longbox.pyw exists")
    check(DOCKER_SRC.read_bytes() == WINDOWS_SRC.read_bytes(),
          "docker and windows editions are byte-identical")
    py_compile.compile(str(DOCKER_SRC), doraise=True, cfile=os.path.join(SCRATCH, "a.pyc"))
    py_compile.compile(str(WINDOWS_SRC), doraise=True, cfile=os.path.join(SCRATCH, "b.pyc"))
    check(True, "both editions byte-compile")
    for tool in ("bump_version.py", "changelog_section.py"):
        py_compile.compile(str(ROOT / "tools" / tool), doraise=True,
                           cfile=os.path.join(SCRATCH, tool + "c"))
    check(True, "tools byte-compile")

    print("Version")
    version = (ROOT / "VERSION").read_text().strip()
    check(re.fullmatch(r"\d+\.\d+\.\d+", version) is not None, "VERSION is X.Y.Z")
    check(lb.__version__ == version, "__version__ matches VERSION")

    print("natural_key")
    names = ["p10.jpg", "p2.jpg", "p1.jpg", "P3.jpg"]
    check(sorted(names, key=lb.natural_key) == ["p1.jpg", "p2.jpg", "P3.jpg", "p10.jpg"],
          "pages sort 1,2,3,10 rather than 1,10,2,3")

    print("derive_meta")
    m = lb.derive_meta("Saga #012 (2013)", {})
    check(m["number"] == "12" or m["number"] == "012", "issue number read from '#012'")
    check(m["year"] == 2013, "year read from '(2013)'")
    check(m["sort_key"] == 12.0, "sort key is the issue number")
    m = lb.derive_meta("WIRED 2024-03", {})
    check((m["year"], m["month"]) == (2024, 3), "magazine date read from 'YYYY-MM'")
    check(m["number"] is None, "magazine date is NOT mistaken for an issue number")
    check(m["sort_key"] == 2024 * 100 + 3, "magazines sort by date")
    m = lb.derive_meta("Annual (2020)", {})
    check(m["number"] is None and m["year"] == 2020,
          "a title with only a year gets NO issue number")
    m = lb.derive_meta("Saga #7.5", {})
    check(m["number"] == "7.5" and m["sort_key"] == 7.5, "half issues keep the decimal")
    m = lb.derive_meta("Whatever", {"number": "42", "year": "1999", "month": "5"})
    check((m["number"], m["year"], m["month"]) == ("42", 1999, 5),
          "ComicInfo values are used when present")
    m = lb.derive_meta("Saga #001", {"number": "9"})
    check(m["number"] == "9", "ComicInfo number wins over the file name")

    print("issue_gaps")
    rows = [{"number": n} for n in ("1", "2", "4", "7")]
    check(lb.issue_gaps(rows) == [3, 5, 6], "finds missing issues between lowest and highest")
    rows = [{"number": n} for n in ("1", "2", "3", "4")]
    check(lb.issue_gaps(rows) == [], "contiguous run reports NO gaps")
    check(lb.issue_gaps([{"number": "5"}]) == [], "a single issue reports no gaps")
    check(lb.issue_gaps([{"number": None}, {"number": None}]) == [],
          "unnumbered books report no gaps")
    check(lb.issue_gaps([{"number": "1"}, {"number": "9000"}]) == [],
          "absurd spans are ignored instead of listing thousands")
    rows = [{"number": "1"}, {"number": "1.5"}, {"number": "2"}]
    check(lb.issue_gaps(rows) == [], "a half issue is not treated as a gap")

    print("archives")
    lib = Path(SCRATCH) / "lib"
    lib.mkdir()
    cbz = lib / "Test #001 (2020).cbz"
    make_cbz(cbz, ["page10.png", "page2.png", "page1.png", "notes.txt", ".hidden.png"])
    pages = lb.page_list(str(cbz))
    check(pages == ("page1.png", "page2.png", "page10.png"),
          "page list is natural-sorted and skips non-images and hidden files")
    data, mime = lb.read_page(str(cbz), 0)
    check(mime == "image/png" and data[:4] == b"\x89PNG", "read_page returns the first image")
    try:
        lb.read_page(str(cbz), 99)
        check(False, "out-of-range page raises")
    except IndexError:
        check(True, "out-of-range page raises IndexError")
    check(lb.page_list(str(lib / "missing.cbz")) == tuple(),
          "a missing file gives an empty page list instead of crashing")
    cover = lb.make_cover(1, str(cbz))
    check(cover.is_file() and cover.stat().st_size > 0, "cover thumbnail is written")
    check(str(cover).startswith(SCRATCH), "cover is written inside the data folder only")

    print("cache follows file changes")
    before = lb.page_list(str(cbz))
    make_cbz(cbz, ["a1.png", "a2.png", "a3.png", "a4.png"])
    st = cbz.stat()
    os.utime(cbz, (st.st_atime, st.st_mtime + 5))
    after = lb.page_list(str(cbz))
    check(len(before) == 3 and len(after) == 4,
          "replacing a file in place is noticed (page cache keyed on mtime)")

    print("ComicInfo.xml")
    info_cbz = lib / "Info #003.cbz"
    make_cbz(info_cbz, ["1.png"])
    with zipfile.ZipFile(info_cbz, "a") as zf:
        zf.writestr("ComicInfo.xml",
                    "<ComicInfo><Number>3</Number><Title>Third</Title>"
                    "<Year>2021</Year><Month>4</Month></ComicInfo>")
    info = lb.read_comicinfo_light(str(info_cbz))
    check(info["number"] == "3" and info["year"] == "2021", "ComicInfo.xml fields are read")
    check(lb.read_comicinfo_light(str(cbz)) == {}, "a CBZ without ComicInfo gives {}")
    bad = lib / "Bad.cbz"
    bad.write_bytes(b"this is not a zip file")
    check(lb.read_comicinfo_light(str(bad)) == {}, "a corrupt archive gives {} instead of crashing")

    print("web app (Flask test client, no server started)")
    lb.init_db()  # main() does this at start-up; the test client skips main()
    client = lb.app.test_client()
    r = client.get("/api/state")
    check(r.status_code == 200 and r.get_json()["version"] == version,
          "/api/state reports the version")
    check(r.get_json()["configured"] is False, "fresh install starts unconfigured")
    r = client.get("/")
    check(r.status_code == 200 and b"LONGBOX" in r.data.upper(), "web UI page is served")
    check(b'placeholder="C:\\\\path\\\\to\\\\library"' in r.data,
          "setup screen shows the generic library placeholder")

    print("library scan")
    scan_root = Path(SCRATCH) / "scanlib"
    (scan_root / "Comics" / "Saga").mkdir(parents=True)
    (scan_root / "Magazines" / "WIRED").mkdir(parents=True)
    (scan_root / "Comics" / "@eaDir").mkdir()
    make_cbz(scan_root / "Comics" / "Saga" / "Saga #001 (2012).cbz", ["1.png"])
    make_cbz(scan_root / "Comics" / "Saga" / "Saga #002 (2012).cbz", ["1.png"])
    make_cbz(scan_root / "Magazines" / "WIRED" / "WIRED 2024-01.cbz", ["1.png"])
    make_cbz(scan_root / "Comics" / "@eaDir" / "Hidden #001.cbz", ["1.png"])
    (scan_root / "Comics" / "Saga" / "Broken #003.cbz").write_bytes(b"not a zip")
    (scan_root / "Comics" / "Saga" / "notes.txt").write_text("not a book")
    lb.CFG["library"] = str(scan_root)
    lb.SCAN["running"] = True
    lb.scan_library()
    con = lb.db()
    rows = {(r["section"], r["series"]): r["n"] for r in con.execute(
        "SELECT section, series, COUNT(*) n FROM books GROUP BY section, series")}
    con.close()
    check(rows.get(("Comics", "Saga")) == 3, "comics are indexed (2 good + 1 corrupt archive, 0 pages)")
    check(rows.get(("Magazines", "WIRED")) == 1, "magazines are indexed in their own section")
    check(not any(k[1] == "Hidden" for k in rows), "@eaDir style system folders are skipped")
    check(lb.SCAN["running"] is False, "scan always clears the 'running' flag")
    check(client.get("/api/state").get_json()["books"] == 4, "state reports the 4 indexed books")
    lb.SCAN["running"] = True
    lb.scan_library()
    check(client.get("/api/state").get_json()["books"] == 4, "a second scan keeps the same 4 books")
    check(client.get("/api/rescan").status_code == 405, "/api/rescan is POST-only")
    r = client.post("/api/rescan", json={})
    check(r.status_code == 200 and r.get_json()["ok"] is True, "POST /api/rescan works")
    page = client.get("/").data.decode("utf-8")
    check("api('/api/rescan',{})" in page and "b!==undefined?{method:'POST'" in page,
          "the Rescan button sends a POST (a GET would fail with 'request failed')")
    import time as _t
    for _ in range(50):
        if not lb.SCAN["running"]:
            break
        _t.sleep(0.1)

    print("logo, icon and color picker")
    r = client.get("/favicon.svg")
    check(r.status_code == 200 and r.mimetype == "image/svg+xml" and b"<svg" in r.data,
          "/favicon.svg serves the app icon")
    page = client.get("/").data.decode("utf-8")
    check("__ICON_TMPL__" not in page, "icon template placeholder is filled in the page")
    check('id="colorbtn"' in page and 'id="colorpop"' in page and "themeApply" in page,
          "color picker is present in the page")
    check("{A}" in lb.ICON_TMPL and "{A}" not in lb.ICON_SVG, "icon template is colorable")
    for f in ("assets/logo.svg", "assets/icon.svg", "assets/ui-mock.svg", "assets/workflow.svg"):
        text = (ROOT / f).read_text(encoding="utf-8")
        import xml.dom.minidom
        xml.dom.minidom.parseString(text)
        check("href=" not in text.replace("xmlns", ""), f + " is valid XML with no external references")
    check((ROOT / "windows" / "longbox.ico").read_bytes()[:4] == b"\x00\x00\x01\x00",
          "windows/longbox.ico is a real .ico file")
    check("assets/logo.svg" in (ROOT / "README.md").read_text(encoding="utf-8"),
          "README shows the logo")

    print("source hygiene")
    for p in (DOCKER_SRC, ROOT / "README.md", ROOT / "docker" / "docker-compose.yml"):
        text = p.read_text(encoding="utf-8")
        for needle in ("example.com", "/volume1", "Komga-Library", "D:\\\\Komga"):
            check(needle not in text, "%s has no '%s'" % (p.name, needle))

    print("\nAll %d checks passed." % passed)


if __name__ == "__main__":
    try:
        main()
    except AssertionError as e:
        print(str(e))
        sys.exit(1)
