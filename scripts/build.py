#!/usr/bin/env python3
"""Build index.html from tools.json. No dependencies."""
import datetime, html, json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
D = json.loads((ROOT / "tools.json").read_text())
e = lambda s: html.escape(str(s), quote=True)
JOBS = dict(flip="Flipping", craft="Crafting", farm="Gold per hour", price="Item prices", sell="Buy and post",
            track="Gold tracking", writs="Crates and writs", gear="Gear upgrades")
checked = datetime.date.fromisoformat(D["checked"])
week_ago = (checked - datetime.timedelta(days=7)).isoformat()
day = lambda d: f"{d.day} {d:%b %Y}"
addons = sorted(D["addons"], key=lambda a: (a.get("before_forever", False), -(a["downloads"] or 0)))
CHEVRON = ('<svg aria-hidden="true" width="12" height="8" viewBox="0 0 14 9" fill="none" stroke="currentColor" '
           'stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M1.5 1.5 7 7l5.5-5.5"/></svg>')


def link(url, text, event):
    return f'<a href="{e(url)}" rel="noopener" data-goatcounter-click="{e(event)}">{e(text)}</a>'


def downloads(a):
    if a["downloads"] is None:
        return "Unknown"
    return ("~" if a["downloads_approx"] else "") + f'{a["downloads"]:,}'


def similar(a):
    """Up to three addons with the same main use, then the most shared uses, then the most downloads."""
    shared = lambda b: len(set(a["jobs"]) & set(b["jobs"]))
    found = [b for b in addons if b is not a and not b.get("before_forever") and shared(b)]
    found.sort(key=lambda b: (b["jobs"][0] != a["jobs"][0], -shared(b), -(b["downloads"] or 0)))
    return ", ".join(b["name"] for b in found[:3])


def row(a):
    slug, features = a["slug"], a.get("features", [])
    updated = day(datetime.date.fromisoformat(a["updated"])) if a["updated"] else "Unknown"
    needs = f'Needs {a["needs"]}' if a["needs"] else "None needed" if a["standalone"] else "Not stated by the author"
    links = link(f"https://www.curseforge.com/wow/addons/{slug}", "Open on CurseForge", "addon-" + slug) + "".join(
        link(a[k], t, f"{k}-{slug}") for k, t in (("source", "Source code"), ("reddit", "Reddit post")) if a.get(k))
    notes = ""
    if a.get("features_partial"):
        notes += '<p class="note">I only found a short description of this addon. See CurseForge for more.</p>'
    if a["verdict"]:
        notes += f'<p><b>{"Tested" if a["tested"] else "Note"}:</b> {e(a["verdict"])}</p>'
    if a["all_versions"]:
        notes += '<p class="note">Downloads include other WoW versions.</p>'
    feature_list = f'<h4>Features</h4><ul class="features">{"".join(f"<li>{e(f)}</li>" for f in features)}</ul>' if features else ""
    label = f'Show {len(features)} features' if features else "Show details"
    hide = "Hide features" if features else "Hide details"
    return f'''<li class="addon" id="addon-{e(slug)}" data-jobs="{" ".join(a["jobs"])}" data-dl="{a["downloads"] or 0}" data-old="{int(a.get("before_forever", False))}" data-up="{a["updated"] or ""}" data-alone="{int(a["standalone"])}" data-fresh="{int((a["updated"] or "") >= week_ago)}" data-open="{int(bool(a.get("source")))}">
<div class="row"><div><h3>{e(a["name"])}</h3><p class="text">{e(a["text"])}</p></div>
<div class="num"><span class="small">Downloads</span><span class="dl">{downloads(a)}</span></div>
<div><span class="small">Last release</span><span class="up">{updated}</span></div>
<label class="add js"><input type="checkbox" aria-label="Compare {e(a["name"])}"><span>Add</span></label></div>
<details name="addon"><summary><span class="show">{label}</span><span class="hide">{hide}</span>{CHEVRON}<span class="sr"> of {e(a["name"])}</span></summary>
<div class="panel">{feature_list}
<dl><div><dt>Good for</dt><dd class="uses">{e(", ".join(JOBS[j] for j in a["jobs"]))}</dd></div><div><dt>Other addons</dt><dd class="needs">{e(needs)}</dd></div><div><dt>Similar addons</dt><dd>{e(similar(a))}</dd></div></dl>
{notes}<p class="links">{links}</p></div></details></li>'''


jobs = f'<button type="button" data-job="" aria-pressed="true"><span>All addons</span><i>{len(addons)}</i></button>' + "".join(
    f'<button type="button" data-job="{k}" aria-pressed="false"><span>{e(t)}</span><i>{sum(k in a["jobs"] for a in addons)}</i></button>'
    for k, t in JOBS.items())
sites = "".join(f'<li>{link(w["url"], w["name"], "site-" + w["name"])}<p>{e(w["text"])}</p></li>' for w in D["websites"])
issue = f'https://github.com/{D["repo"]}/issues/new?template=suggest-addon.yml'
counter = (f'<script data-goatcounter="https://{e(D["goatcounter"])}.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>'
           if D["goatcounter"] else "")
title = f"{len(addons)} gold-making addons for WoW: Forever, sorted by what they do"
desc = "Compare auction house, crafting, farming and gold tracking addons for World of Warcraft: Forever, with features, download counts and last release dates."
owner, repo = D["repo"].split("/")
T = (ROOT / "scripts" / "template.html").read_text()
for k, v in dict(TITLE=e(title), DESC=e(desc), URL=f"https://{owner}.github.io/{repo}/", COUNT=len(addons),
                 JOBS=jobs, ROWS="\n".join(map(row, addons)), SITES=sites, ISSUE=e(issue),
                 CHECKED=day(checked), COUNTER=counter).items():
    T = T.replace("{{" + k + "}}", str(v))
(ROOT / "index.html").write_text(T)
print(f"index.html built with {len(addons)} addons and {len(D['websites'])} websites")
