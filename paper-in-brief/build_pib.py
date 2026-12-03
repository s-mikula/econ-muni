#!/usr/bin/env python3
"""Build a copy-paste Paper-in-brief page for Umbraco from a fields JSON, and optionally zip it.

Usage:
    python3 build_pib.py fields.json OUTDIR [--taxonomy taxonomy.md] [--zip]

The page lists the fields in the order of the MicroLab spec (paper-in-brief.md). Each field has a copy button: plain-text fields copy as text, rich-text
fields copy as formatted text or as HTML. The script stops if a limit or a controlled list is violated.

fields.json keys:
    slug            file-name stem, e.g. "2025-10-16_mikula-pytlikova_desulfurization"
    title           paper title as published
    url             stable URL (DOI link preferred); "" if none
    authors_full    [{"name", "affiliation", "email"}]; unknown e-mail -> "" (shown as a gap to fill)
    apa             APA citation, HTML allowed (<em>, <a>)
    brief           list of paragraphs (plain text)
    figs            up to 2 x [id, file, label, alt text, caption HTML]; figure files sit next to the JSON
    findings        exactly 5 strings
    topics          1+ entries from the Topics section of taxonomy.md (a paper may have several)
    projects        0+ strings from the funding acknowledgements, "Project title (Funder, grant no.)"
    date            YYYY-MM-DD
    teaser          plain text
"""
import argparse, datetime, html, json, os, re, sys, zipfile

# Word limits from paper-in-brief.md -- update when the spec changes
TEASER_MAX, BRIEF_MAX, EXHIBITS_MAX, FINDINGS_N = 50, 350, 2, 5
FINDING_MAX, NOTE_MAX, ALT_MAX = 25, 80, 35

ap = argparse.ArgumentParser()
ap.add_argument("fields"); ap.add_argument("outdir")
ap.add_argument("--taxonomy", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "taxonomy.md"))
ap.add_argument("--zip", action="store_true", help="also write OUTDIR/<slug>.zip with page, figures, fields and review.md")
a = ap.parse_args()
F = json.load(open(a.fields)); src_dir = os.path.dirname(os.path.abspath(a.fields))
E = html.escape


def taxonomy(path):
    sec, out = None, {}
    for line in open(path, encoding="utf-8"):
        if line.startswith("## "):
            sec = line[3:].strip().lower(); out[sec] = []
        elif sec and line.startswith("- "):
            out[sec].append(line[2:].split(" — ")[0].strip())
    return out


T = taxonomy(a.taxonomy)
words = lambda s: len(re.sub(r"<[^>]+>", "", s).split())
errors = []
nt, nb = words(F["teaser"]), sum(words(p) for p in F["brief"])
if nt > TEASER_MAX: errors.append(f"teaser has {nt} words (max {TEASER_MAX})")
if nb > BRIEF_MAX: errors.append(f"brief has {nb} words (max {BRIEF_MAX})")
if len(F["findings"]) != FINDINGS_N: errors.append(f"{len(F['findings'])} key findings (need {FINDINGS_N})")
if len(F["figs"]) > EXHIBITS_MAX: errors.append(f"{len(F['figs'])} exhibits (max {EXHIBITS_MAX})")
for i, x in enumerate(F["findings"], 1):
    if words(x) > FINDING_MAX: errors.append(f"key finding {i} has {words(x)} words (max {FINDING_MAX})")
for f in F["figs"]:
    if words(f[4]) > NOTE_MAX: errors.append(f"note of {f[2]} has {words(f[4])} words (max {NOTE_MAX})")
    if words(f[3]) > ALT_MAX: errors.append(f"alt text of {f[2]} has {words(f[3])} words (max {ALT_MAX})")
if not F.get("topics"): errors.append("no topics")
bad = [v for v in F.get("topics", []) if v not in T.get("topics", [])]
if bad: errors.append(f"topics not in taxonomy.md: {bad}")
if any(not str(p).strip() for p in F.get("projects", [])): errors.append("empty project entry")
try: datetime.date.fromisoformat(F["date"])
except Exception: errors.append(f"date {F['date']!r} is not YYYY-MM-DD")
for f in F["figs"]:
    if not os.path.exists(os.path.join(src_dir, f[1])): errors.append(f"missing figure file {f[1]}")
if errors: sys.exit("build_pib: " + "; ".join(errors))

names = [x["name"] for x in F["authors_full"]]
surname = lambda n: n.split()[-1]
page_name = ", ".join(surname(n) for n in names) + ": " + F["title"]
author_string = names[0] if len(names) == 1 else ", ".join(names[:-1]) + " & " + names[-1]
email = lambda e: f'<a href="mailto:{E(e)}">{E(e)}</a>' if e else "<mark>[e-mail missing]</mark>"
authors_html = "<ul>\n" + "\n".join(
    f'  <li><strong>{E(x["name"])}</strong>, {E(x["affiliation"])}, {email(x.get("email", ""))}</li>'
    for x in F["authors_full"]) + "\n</ul>"
figs = "\n".join(f'<figure>\n  <img src="{f}" width="800" alt="{E(alt)}">\n  <figcaption>{cap}</figcaption>\n</figure>'
                 for _, f, _, alt, cap in F["figs"])
ul = lambda xs: "<ul>\n" + "\n".join(f"  <li>{E(x)}</li>" for x in xs) + "\n</ul>"

fields = [  # (id, label, body HTML, plain-text field?)
    ("pagename", "Page name", E(page_name), True),
    ("title", "Paper title", E(F["title"]), True),
    ("url", "Stable URL", E(F.get("url", "")), True),
    ("authors", "Authors with affiliation and e-mail", authors_html, False),
    ("citation", "Citation (APA)", f"<p>{F['apa']}</p>", False),
    ("brief", f"Paper-in-brief text · {nb} words (max {BRIEF_MAX})", "\n".join(f"<p>{E(p)}</p>" for p in F["brief"]), False),
    ("graphical", f"Graphical abstract · {len(F['figs'])} exhibit(s), 800 px wide", figs, False),
    ("findings", f"Key findings · {FINDINGS_N}", "<ol>\n" + "\n".join(f"  <li>{E(x)}</li>" for x in F["findings"]) + "\n</ol>", False),
    ("topics", "Closest topic(s)", E("; ".join(F["topics"])), True),
    ("projects", "Projects", ul(F["projects"]) if F.get("projects") else "<p>—</p>", False),
    ("date", "Publication date (YYYY-MM-DD)", E(F["date"]), True),
    ("authorstring", "Authors (one string)", E(author_string), True),
    ("teaser", f"Teaser/abstract · {nt} words (max {TEASER_MAX})", E(F["teaser"]), True),
]


def block(fid, label, body, plain):
    btns = (f"<button onclick=\"cp('{fid}',1)\">Copy</button>" if plain else
            f"<button onclick=\"cp('{fid}',0)\">Copy formatted</button><button onclick=\"cp('{fid}',1)\">Copy HTML</button>")
    src = html.unescape(re.sub(r"<[^>]+>", "", body)) if plain else body
    return (f'<section class="f{" plain" if plain else ""}">\n<div class="hd"><h2>{label}</h2><span>{btns}</span></div>\n'
            f'<div class="body" id="{fid}">{body}</div>\n<textarea id="{fid}-src" readonly>{E(src)}</textarea>\n</section>')


page = f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<title>{E(page_name)}</title>
<style>
body{{font:16px/1.55 Georgia,serif;max-width:900px;margin:2rem auto;padding:0 1rem;color:#222}}
h1{{font-size:1.3rem}} .note{{font:14px/1.5 system-ui,sans-serif;color:#555;background:#f5f5f2;padding:.8rem 1rem;border-radius:6px}}
.f{{border:1px solid #ddd;border-radius:8px;margin:1rem 0;padding:.7rem 1rem}}
.f.plain .body{{font-family:system-ui,sans-serif;font-size:15px}}
.hd{{display:flex;justify-content:space-between;align-items:center;gap:1rem;font-family:system-ui,sans-serif}}
.hd h2{{font-size:.8rem;text-transform:uppercase;letter-spacing:.04em;color:#666;margin:0}}
button{{font:13px system-ui,sans-serif;margin-left:.4rem;padding:.3rem .6rem;border:1px solid #bbb;border-radius:4px;background:#fff;cursor:pointer}}
button:hover{{background:#eee}} textarea{{display:none}} mark{{background:#fde68a}}
figure{{margin:0 0 1.2rem}} img{{max-width:100%;height:auto;border:1px solid #eee}} figcaption{{font-size:.9rem;color:#444;margin-top:.4rem}}
</style></head><body>
<h1>{E(page_name)}</h1>
<p class="note">Fields follow the MicroLab Paper-in-brief spec. Plain-text fields have one <b>Copy</b> button; rich-text fields have
<b>Copy formatted</b> (Umbraco rich-text editor) and <b>Copy HTML</b> (its source-code view). Image files are in the same folder:
after uploading them to the Umbraco media library, update each <code>src</code> to the media URL. Items to check are in <code>review.md</code>.</p>
{chr(10).join(block(*f) for f in fields)}
<script>
function cp(id,raw){{
 if(raw){{navigator.clipboard.writeText(document.getElementById(id+'-src').value).then(()=>flash(id));return;}}
 const el=document.getElementById(id),r=document.createRange();r.selectNodeContents(el);
 const s=getSelection();s.removeAllRanges();s.addRange(r);document.execCommand('copy');s.removeAllRanges();flash(id);
}}
function flash(id){{const e=document.getElementById(id);e.style.background='#eef6ea';setTimeout(()=>e.style.background='',500);}}
</script></body></html>'''

os.makedirs(a.outdir, exist_ok=True)
page_path = os.path.join(a.outdir, f"{F['slug']}.html")
open(page_path, "w", encoding="utf-8").write(page)
if a.zip:
    zp = os.path.join(a.outdir, f"{F['slug']}.zip")
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        z.write(page_path, os.path.basename(page_path))
        z.write(a.fields, f"{F['slug']}.json")
        for f in F["figs"]: z.write(os.path.join(src_dir, f[1]), f[1])
        rv = os.path.join(src_dir, "review.md")
        if os.path.exists(rv): z.write(rv, "review.md")
print(f"ok {F['slug']} | teaser {nt}/{TEASER_MAX} | brief {nb}/{BRIEF_MAX} | {page_name}")
