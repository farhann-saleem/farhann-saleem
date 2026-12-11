"""Count merged pull requests and reported issues per project, for build_profile.py.

Needs the GitHub CLI: python3 scripts/contributions.py
Attendance and profile entries are skipped so the graph only counts real work.
"""
import json
import re
import subprocess
from collections import Counter
from pathlib import Path

USER = "farhann-saleem"
NOT_OUTSIDE = {USER, "medigify", "GDGoC-LGU", "usmaniqbalkhan", "Farah-Maqbool", "AkarshVyas", "recodehive", "TasteLensAI"}
NOT_WORK = re.compile(r"\b(attendance|profile)\b", re.I)


def count(kind, *flags):
    found = json.loads(subprocess.check_output([
        "gh", "search", kind, f"--author={USER}", *flags, "--limit", "500", "--json", "repository,title"]))
    names = Counter(x["repository"]["nameWithOwner"] for x in found
                    if x["repository"]["nameWithOwner"].split("/")[0] not in NOT_OUTSIDE
                    and not NOT_WORK.search(x["title"]))
    return dict(names.most_common())


out = Path(__file__).parent / "src" / "contributions.json"
out.write_text(json.dumps({"prs": count("prs", "--merged"), "issues": count("issues")}, indent=2) + "\n")
print(out.read_text())
