"""Caption checker for the ikramulhaq-accountant LinkedIn workflow (v2, 30 Dec 2026).
Usage: python3 tools/lint_caption.py caption.txt  -> exits 1 on any failure."""
import re, sys
t = open(sys.argv[1], encoding="utf-8").read().strip()
tags = re.findall(r"#\w+", t)
body = re.split(r"\n\s*#\w", t)[0]
fails = []
n = len(t)
if not 700 <= n <= 1300: fails.append(f"length {n} outside 700-1300 (target 700-1200)")
if len(tags) > 5: fails.append(f"{len(tags)} hashtags (max 5)")
if len(set(t.lower() for t in tags)) != len(tags): fails.append("duplicate hashtag")
banned = {
    r"share your (approach|view|thoughts)": "generic comment CTA",
    r"follow (me )?for (daily|more)": "follow CTA",
    r"\b(comment|like|repost) (if|below|to)\b": "engagement bait",
    r"\bagree\?": "engagement bait",
    r"\b(is|are|was|were) not\b[^.?\n]{0,80}[.?]\s+(It|They|That) (is|are|was|were)\b": "'not X. It is Y' pattern",
    r"it'?s not (just )?[^,.]{1,40}, it'?s": "'not X, it's Y' pattern",
    r"^myth:": "Myth/Fact template", r"^picture (this|two)": "'Picture this' template",
    r"in today'?s (fast-paced|world)": "cliche", r"game[- ]changer": "cliche", r"\bdelve\b": "AI tell",
    r"let'?s dive in": "cliche", r"unlock": "cliche",
    r"\bi (have|'ve) (worked|spent|led|managed)|\bin my \d+ years\b|\bmy clients?\b": "possible invented personal claim",
    r"\[|\]": "square brackets / placeholders",
}
for pat, why in banned.items():
    if re.search(pat, t, re.I | re.M): fails.append(why)
if t.count("—") > 2: fails.append("more than 2 em dashes")
if re.search(r"https?://", t): fails.append("external link in caption")
print(f"chars={n} hashtags={len(tags)} {' '.join(tags)}")
print("PASS" if not fails else "FAIL: " + "; ".join(fails))
sys.exit(1 if fails else 0)
