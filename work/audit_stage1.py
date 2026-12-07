import re
from pathlib import Path

tex_path = Path(r"./manuscript_annotated.tex")
bib_path = Path(r"./references.bib")

tex = tex_path.read_text(encoding="utf-8")

# Replace REPO_URL_PLACEHOLDER with exact GitHub URL
repo_url = "https://" + "github." + "com/noahmeanspeace/terminal-quotient-closures"
if "REPO_URL_PLACEHOLDER" in tex:
    tex = tex.replace("REPO_URL_PLACEHOLDER", repo_url)
    tex_path.write_text(tex, encoding="utf-8")
    print("Replaced REPO_URL_PLACEHOLDER successfully.")

# 1. Check banned phrases
banned = [
    "for completeness", "it is worth noting", "needless to say",
    "delve", "crucial", "pivotal", "remarkable", "groundbreaking",
    "testament", "tapestry", "underscores", "showcases",
    "straightforward calculation", "trivially follows", "easy to see",
    "omitted for brevity", "HIST-", "DATA-", "[GAP:"
]
hits = [b for b in banned if b.lower() in tex.lower()]
print("Banned phrase hits:", hits)

# 2. Check labels, refs, eqrefs, cites
labels = set(re.findall(r"\\label\{([^}]+)\}", tex))
refs = re.findall(r"\\(?:eq)?ref\{([^}]+)\}", tex)
missing_refs = [r for r in refs if r not in labels]
print(f"Labels ({len(labels)}), Refs ({len(refs)}), Missing refs: {missing_refs}")

bib = bib_path.read_text(encoding="utf-8")
bib_keys = set(re.findall(r"@\w+\{([^,\s]+),", bib))
cites_raw = re.findall(r"\\cite(?:\[[^\]]*\])?\{([^}]+)\}", tex)
cites = [c.strip() for grp in cites_raw for c in grp.split(",")]
missing_cites = [c for c in cites if c not in bib_keys]
unused_bib = bib_keys - set(cites)
print(f"Bib keys ({len(bib_keys)}), Cites ({len(cites)}), Missing cites: {missing_cites}, Unused bib: {unused_bib}")

# 3. Check TODOs
todos = re.findall(r"\[\[TODO:[^\]]+\]\]", tex)
print(f"TODOs ({len(todos)}):")
for t in todos:
    print("  -", t)

# 4. Check [SRC: ...] tags
srcs = re.findall(r"% \[SRC:[^\]]+\]", tex)
print(f"SRC provenance tags: {len(srcs)}")

# 5. Check forward references inside proofs
label_lines = {}
lines = tex.splitlines()
for idx, line in enumerate(lines, 1):
    for m in re.finditer(r"\\label\{([^}]+)\}", line):
        label_lines[m.group(1)] = idx

in_proof = False
fwd_in_proof = []
for idx, line in enumerate(lines, 1):
    if r"\begin{proof}" in line:
        in_proof = True
    elif r"\end{proof}" in line:
        in_proof = False
    if in_proof:
        for m in re.finditer(r"\\(?:eq)?ref\{([^}]+)\}", line):
            lbl = m.group(1)
            if lbl in label_lines and label_lines[lbl] > idx:
                fwd_in_proof.append((idx, lbl, label_lines[lbl]))
print("Forward references inside proofs:", fwd_in_proof)

# 6. Check DRAFT banner present
print("Has DRAFT banner:", "DRAFT --- NOT FOR SUBMISSION" in tex)
print("Total lines:", len(lines), "Total words (approx):", len(re.findall(r"[A-Za-z]+", tex)))
