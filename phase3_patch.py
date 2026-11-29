"""Phase 3 patch. Run once from your project folder:  python phase3_patch.py
It edits datareport.py, app.py and translate.py, and saves a copy of each as *.bak first.
If a line it expects is not found, it skips that edit and tells you."""
import os, shutil

def patch(path, edits, append=None, marker=None):
    if not os.path.exists(path):
        print("MISSING", path); return
    s = open(path, encoding="utf-8").read()
    if marker and marker in s:
        print("already done:", path); return
    out, ok = s, True
    for old, new in edits:
        if out.count(old) != 1:
            print("SKIPPED an edit in", path, "(expected line not found exactly once)"); ok = False; continue
        out = out.replace(old, new)
    if append:
        out += append
    if out != s:
        shutil.copyfile(path, path + ".bak")
        open(path, "w", encoding="utf-8").write(out)
        print("patched:", path, "" if ok else "(partly)")

patch("datareport.py", [
    ("    odd = []\n    for c in nums[:8]:\n",
     "    odd = []\n    odd_info = []\n    for c in nums[:8]:\n"),
    ("            odd.append(c)\n",
     "            odd.append(c)\n            odd_info.append({\"col\": c, \"n\": k, \"max\": fmt(v.max())})\n"),
    ("        \"rows\": n, \"cols\": len(df.columns), \"quality\": quality,\n",
     "        \"rows\": n, \"cols\": len(df.columns), \"quality\": quality, \"dups\": dup, \"odd\": odd_info,\n"),
], marker='"dups": dup')

patch("app.py", [
    ('@app.route("/")\ndef home():\n    return render_template("hub.html")\n',
     '@app.route("/")\ndef home():\n'
     '    stats = None\n'
     '    if current_user.is_authenticated:\n'
     '        q = Analysis.query.filter_by(user_id=current_user.id)\n'
     '        last = q.order_by(Analysis.created_at.desc()).first()\n'
     '        stats = {"files": q.count(), "last": last.created_at.strftime("%d %b %Y") if last else ""}\n'
     '    return render_template("hub.html", stats=stats)\n'),
], marker="stats = {\"files\"")

patch("translate.py", [], marker="Data quality check", append='''

# ---- Phase 3 (please have a Tamil speaker check these)
TA.update({
    "Data quality check": "தரவுத் தர சோதனை", "Duplicate rows": "நகல் வரிசைகள்", "Empty cells": "காலிக் கட்டங்கள்",
    "Columns with gaps": "இடைவெளி உள்ள நெடுவரிசைகள்", "Complete": "முழுமை",
    "Unusual values": "வழக்கத்துக்கு மாறான மதிப்புகள்", "Highest": "அதிகபட்சம்",
    "How we calculated this": "இதை எப்படிக் கணக்கிட்டோம்",
    "Files you analysed": "நீங்கள் பகுப்பாய்வு செய்த கோப்புகள்", "Last upload": "கடைசிப் பதிவேற்றம்",
})
''')
