#!/usr/bin/env python3
"""Sort le texte visible du deck (HTML hors <pre> et <script>, puis libellés SVG du JS)."""
import html
import re
import sys

s = open(sys.argv[1], encoding="utf-8").read()
corps = s[s.find("<section"):]
sans_js = re.sub(r"<script.*?</script>", "", corps, flags=re.S)
sans_pre = re.sub(r"<pre.*?</pre>", "", sans_js, flags=re.S)
texte = html.unescape(re.sub(r"<[^>]+>", "\n", sans_pre))
print("== HTML")
for ligne in texte.split("\n"):
    if ligne.strip():
        print(ligne.strip())
print("== SVG")
js = "".join(re.findall(r"<script[^>]*>(.*?)</script>", corps, flags=re.S))
for t in sorted(set(re.findall(r"'([^'\n]{3,})'", js))):
    if re.search(r"[a-zàâéèêîôûç]{3}", t) and not re.search(r"[{}();=]|^#|^url|^p-|^v-", t):
        print(t)
