"""Build a local submission from committed files. Never publish the roster."""
import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
import subprocess
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
CSS = """
body {max-width: 860px; margin: auto; padding: 3vw; color: #172f42;
      font: 17px/1.53 "Segoe UI", Arial, sans-serif}
h1 {border-top: 6px solid #06736a; padding-top: 18px; line-height: 1.15}
h2 {color: #075e59; margin-top: 1.6em}
a {color: #075c89; text-underline-offset: 3px}
table {border-collapse: collapse; width: 100%; font-size: .92em}
th,td {padding: .42em; border-bottom: 1px solid #bdd5d4; vertical-align: top}
th {background: #e2f2ef; text-align: left}
img {max-width: 100%; max-height: 490px; display:block; margin:auto}
@page {size:A4; margin:14mm}
@media print {
 body {padding:0; font-size:10pt; line-height:1.32}
 h1 {font-size:20pt} h2 {font-size:14pt; margin-top:10pt; break-after:avoid}
 p {margin:6pt 0} table, tr, img {break-inside:avoid}
 h2:nth-of-type(4), h2:nth-of-type(5), h2:nth-of-type(7) {break-before:page}
 img {max-height:76mm} a {color:inherit; text-decoration:none}
}
"""


def personalize(text, roster):
    members = roster["members"]
    number = roster["submitter"]
    if not isinstance(members, list) or len(members) != 4 or len(set(members)) != 4:
        raise ValueError("Four distinct members required")
    if type(number) is not int or not 1 <= number <= 4:
        raise ValueError("Invalid submitter")
    for value in [*members, roster["group"]]:
        if not isinstance(value, str) or not re.fullmatch(r"[\w .Ёё'-]+", value.strip()) or value != value.strip():
            raise ValueError("Invalid participant name or group")
    for i, member in enumerate(members, 1):
        if text.count(f"| № {i} |") != 1:
            raise ValueError(f"Missing or ambiguous role {i}")
        text = text.replace(f"| № {i} |", f"| № {i} · {member} |", 1)
    info = f"**Группа {roster['group']}** · Ответственный за сдачу — {members[number-1]}"
    return text.replace("**Основной результат.**", info + "\n\n**Основной результат.**", 1)


def build(roster=None):
    import markdown

    raw = subprocess.check_output(["git", "archive", "--format=zip", "HEAD"], cwd=ROOT)
    files = {}
    with ZipFile(BytesIO(raw)) as archive:
        for path in archive.namelist():
            p = Path(path)
            if p.parts[0] in {"src", "tests", "configs", "results", "reports", "scripts"} or len(p.parts) == 1:
                if p.suffix in {".py", ".md", ".json", ".png", ".csv", ".txt", ".ini"}:
                    files[path] = archive.read(path)
    report = files["reports/report.md"].decode("utf-8")
    if roster:
        report = personalize(report, roster)
        files["reports/report.md"] = report.encode()
    html = markdown.markdown(report, extensions=["tables", "sane_lists"])
    page = f'<!doctype html><html lang="ru"><meta charset="utf-8"><title>Code&amp;Brew · Трек A</title><style>{CSS}</style><body>{html}</body></html>'
    files["reports/report.html"] = page.encode()
    files["SHA256SUMS.txt"] = "".join(
        f"{sha256(files[k]).hexdigest()}  {k}\n" for k in sorted(files)
    ).encode()
    buf = BytesIO()
    with ZipFile(buf, "w") as archive:
        for k in sorted(files):
            archive.writestr(ZipInfo(k), files[k], compress_type=ZIP_DEFLATED)
    payload = buf.getvalue()
    if len(payload) > 9_000_000:
        raise ValueError("Above the project target of 9 MB")
    return payload


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--roster", type=Path, help="Local JSON file, keep private")
    parser.add_argument("--output", type=Path, default=ROOT / "dist/CodeBrew-A.zip")
    args = parser.parse_args()
    roster = json.loads(args.roster.read_text(encoding="utf-8-sig")) if args.roster else None
    if args.roster and not roster:
        parser.error("Empty roster")
    payload = build(roster)
    args.output.parent.mkdir(exist_ok=True, parents=True)
    with args.output.open("xb") as out:
        out.write(payload)
    print(args.output, len(payload), "bytes", sha256(payload).hexdigest())
