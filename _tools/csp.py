#!/usr/bin/env python3
"""Run after editing any page's inline <script>:   python3 _tools/csp.py
Puts the SHA-256 of every inline script into that page's Content-Security-Policy, so scripts need no
'unsafe-inline' (an injected script would not run). Also makes sure every page loads /frame.js (anti-framing)."""
import base64, glob, hashlib, re, sys
root = __file__.rsplit("/_tools/", 1)[0] if "/_tools/" in __file__ else "."
SCRIPT = re.compile(r"<script(?P<attrs>[^>]*)>(?P<body>.*?)</script>", re.S | re.I)
changed = 0
for path in sorted(glob.glob(root + "/**/*.html", recursive=True)):
    if "/_tools/" in path or "/en/" in path:
        continue
    s = open(path, encoding="utf-8").read()
    if "Content-Security-Policy" not in s:
        continue
    hashes = []
    for m in SCRIPT.finditer(s):
        a = m.group("attrs").lower()
        if "src=" in a or "application/ld+json" in a:
            continue
        h = base64.b64encode(hashlib.sha256(m.group("body").encode("utf-8")).digest()).decode()
        if h not in hashes:
            hashes.append(h)
    src = "script-src 'self'" + "".join(f" 'sha256-{h}'" for h in hashes)
    n = re.sub(r"script-src [^;]*;", src + ";", s, count=1)
    if '<script src="/frame.js"></script>' not in n:
        n = re.sub(r'(<meta http-equiv="Content-Security-Policy"[^>]*>)', r'\1\n<script src="/frame.js"></script>', n, count=1)
    if n != s:
        open(path, "w", encoding="utf-8").write(n); changed += 1
        print("updated", path.replace(root + "/", ""), len(hashes), "inline script hash(es)")
print("done,", changed, "page(s) changed")
