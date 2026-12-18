#!/usr/bin/env python3
"""Add, hide, show or remove a team member. The site rebuilds from content_data/team.json.

  python3 tools/team.py list
  python3 tools/team.py add "Name" "Role" "Qualification or experience"
  python3 tools/team.py hide "Name"      # keeps the record, removes from the site
  python3 tools/team.py show "Name"
  python3 tools/team.py remove "Name"    # deletes the record
Then run: python3 build.py && python3 check.py
"""
import json, sys
from pathlib import Path

F = Path(__file__).resolve().parent.parent / "content_data" / "team.json"
team = json.loads(F.read_text(encoding="utf-8"))


def find(name):
    hits = [m for m in team if m["name"].lower() == name.lower()]
    if not hits:
        sys.exit(f"No team member named {name!r}. Use: list")
    return hits[0]


cmd, args = (sys.argv[1] if len(sys.argv) > 1 else "list"), sys.argv[2:]
if cmd == "list":
    for m in team:
        print(("  " if m.get("active", True) else "x ") + m["name"] + " | " + " | ".join(m["lines"]))
    sys.exit()
if cmd == "add" and len(args) >= 2:
    if any(m["name"].lower() == args[0].lower() for m in team):
        sys.exit("Already exists. Remove or hide it first.")
    team.append({"name": args[0], "lines": args[1:], "photo": "", "active": True})
elif cmd in ("hide", "show") and args:
    find(args[0])["active"] = cmd == "show"
elif cmd == "remove" and args:
    team.remove(find(args[0]))
else:
    sys.exit(__doc__)
F.write_text(json.dumps(team, ensure_ascii=False, indent=1), encoding="utf-8")
print("Saved. Now run: python3 build.py && python3 check.py")
