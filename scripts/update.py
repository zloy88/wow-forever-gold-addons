#!/usr/bin/env python3
"""Refresh download counts and release dates in tools.json, then rebuild index.html.

CurseForge data is read through the public cfwidget.com service.
Addons it does not know keep the values already in tools.json.
"""
import datetime, json, pathlib, subprocess, sys, time, urllib.error, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
FILE = ROOT / "tools.json"
data = json.loads(FILE.read_text())
missing = []
for a in data["addons"]:
    req = urllib.request.Request(
        "https://api.cfwidget.com/wow/addons/" + a["slug"], headers={"User-Agent": "addon-list"})
    try:
        cf = json.load(urllib.request.urlopen(req, timeout=25))
    except (urllib.error.URLError, TimeoutError, ValueError):
        missing.append(a["name"])
        continue
    # Forever is game version 1.60.x; ignore releases for other WoW versions.
    forever = [f for f in cf.get("files", []) if any(v.startswith("1.60") for v in f.get("versions", []))]
    other = [f for f in cf.get("files", []) if not any(v.startswith("1.60") for v in f.get("versions", []))]
    a["downloads"] = cf["downloads"]["total"]
    a["downloads_approx"] = False
    a["all_versions"] = bool(other) or any(
        not v.startswith("1.60") for f in forever for v in f.get("versions", []))
    # Projects older than the Forever beta carry downloads from other WoW versions.
    a["before_forever"] = cf["created_at"][:10] < "2026-08-01"
    if forever:
        a["updated"] = max(f["uploaded_at"] for f in forever)[:10]
    time.sleep(0.5)
data["checked"] = datetime.date.today().isoformat()
FILE.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
print(f"{len(data['addons']) - len(missing)} updated. Not available: {', '.join(missing) or 'none'}")
subprocess.run([sys.executable, str(ROOT / "scripts" / "build.py")], check=True)
