#!/usr/bin/env python3
"""Build the Emu68-contribs archive from the latest release of every tool.

The tools are the submodules of .gitmodules: nothing is compiled here, the
published archive of each one is downloaded and repacked in its own drawer.
Needs Python 3, and lha (or 7z) when a release is an .lha archive.

    python3 pack.py [--date YYYY-MM-DD]

The result is dist/Emu68-contribs_<date>.lha.
"""

import argparse
import configparser
import datetime
import io
import json
import pathlib
import shutil
import struct
import subprocess
import sys
import tempfile
import urllib.request
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent
TOP = "Emu68-contribs"
AGENT = {"User-Agent": "emu68-contribs-pack"}


def modules():
    """(category, name, "owner/repository") of every submodule."""
    parser = configparser.ConfigParser()
    parser.read_string((ROOT / ".gitmodules").read_text().replace("\t", ""))
    for section in parser.sections():
        category, name = parser[section]["path"].split("/")
        url = parser[section]["url"].removesuffix(".git")
        yield category, name, "/".join(url.split("/")[-2:])


def fetch(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=AGENT)) as answer:
        return answer.read()


def latest_release(repository):
    release = json.loads(fetch(f"https://api.github.com/repos/{repository}/releases/latest"))
    for asset in release["assets"]:
        if asset["name"].lower().endswith((".lha", ".zip")):
            return release["tag_name"], asset["name"], fetch(asset["browser_download_url"])
    sys.exit(f"{repository}: no .lha or .zip in release {release['tag_name']}")


def unpack(name, data):
    """(path, date tuple, bytes) of every file of an archive."""
    if name.lower().endswith(".zip"):
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            return [(i.filename.replace("\\", "/"), i.date_time, archive.read(i))
                    for i in archive.infolist() if not i.is_dir()]

    with tempfile.TemporaryDirectory() as work:
        work = pathlib.Path(work)
        (work / name).write_bytes(data)
        out = work / "out"
        out.mkdir()
        if shutil.which("lha"):
            subprocess.run(["lha", "xq", str(work / name)], cwd=out, check=True,
                           stdout=subprocess.DEVNULL)
        elif shutil.which("7z"):
            subprocess.run(["7z", "x", "-y", f"-o{out}", str(work / name)], check=True,
                           stdout=subprocess.DEVNULL)
        else:
            sys.exit(f"{name}: install lha or 7z")
        return [(f.relative_to(out).as_posix(),
                 datetime.datetime.fromtimestamp(f.stat().st_mtime).timetuple()[:6],
                 f.read_bytes())
                for f in sorted(out.rglob("*")) if f.is_file()]


def flatten(files):
    """Drop the drawer all the files are in, and the sources (see the submodules)."""
    parts = [path.split("/") for path, _, _ in files]
    if all(len(p) > 1 for p in parts) and len({p[0].lower() for p in parts}) == 1:
        parts = [p[1:] for p in parts]
    for p, (_, date, data) in zip(parts, files):
        if p[0].lower() != "src":
            yield "/".join(p), date, data


def crc16(data):
    crc = 0
    for byte in data:
        crc ^= byte
        for _ in range(8):
            crc = (crc >> 1) ^ 0xA001 if crc & 1 else crc >> 1
    return crc


def lha_entry(path, date, data):
    """A level 0 LHA entry, stored (-lh0-): every Amiga lha reads it."""
    year, month, day, hour, minute, second = date
    stamp = ((year - 1980) << 25 | month << 21 | day << 16
             | hour << 11 | minute << 5 | second // 2)
    name = path.encode("latin-1")
    header = (b"-lh0-" + struct.pack("<IIIBBB", len(data), len(data), stamp, 0, 0, len(name))
              + name + struct.pack("<H", crc16(data)))
    return struct.pack("BB", len(header), sum(header) & 0xFF) + header + data


def third_party():
    """The notices the binaries of the pack must travel with."""
    source = (ROOT / "tools/Emu68Edid/src/DecodeEDID.c").read_text(encoding="latin-1")
    return ("Emu68Edid contains code under this licence:\n\n"
            + source[:source.index("*/") + 2] + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--date", default=datetime.date.today().isoformat())
    date = parser.parse_args().date
    stamp = (*map(int, date.split("-")), 0, 0, 0)

    entries = []
    lines = []
    for category, name, repository in modules():
        tag, asset, data = latest_release(repository)
        drawer = f"{TOP}/{name}" if category == "tools" else f"{TOP}/Utilities/{name}"
        files = list(flatten(unpack(asset, data)))
        entries += [(f"{drawer}/{path}", when, content) for path, when, content in files]
        lines.append(f"{name:<18} {tag:<8} https://github.com/{repository}")
        print(f"{name:<18} {tag:<8} {len(files)} file(s)")

    readme = (f"Emu68-contribs {date}\n\n"
              "Tools for PiStorm / Emu68 Amigas by flype, each in its own drawer with\n"
              "its documentation. Utilities/ holds programs that do not need Emu68.\n\n"
              + "\n".join(lines) + "\n\n"
              "Licence: Mozilla Public License 2.0 (see LICENSE), unless said otherwise.\n\n"
              + third_party())
    entries.append((f"{TOP}/ReadMe", stamp, readme.encode("latin-1")))
    entries.append((f"{TOP}/LICENSE", stamp, (ROOT / "LICENSE").read_bytes()))

    out = ROOT / "dist" / f"{TOP}_{date}.lha"
    out.parent.mkdir(exist_ok=True)
    out.write_bytes(b"".join(lha_entry(*e) for e in entries) + b"\0")
    print(f"{out.relative_to(ROOT)}: {len(entries)} files, {out.stat().st_size} bytes")


if __name__ == "__main__":
    main()
