"""
record_chat_alexis.py  --  record a whole Claude Desktop chat (exported or copied as Markdown,
"## You" / "## Claude" blocks, or plain text copied from Claude Desktop) as one trial in desktop_answers_alexis.csv.

Each "## You" block is matched to a question in desktop_questions_alexis.md by its text; the
next "## Claude" block is the answer: its last JSON line {"value": ..., "unit": ...} and its
verification IDs (V-...) fill that question's row for the given trial.  Blocks that are not
one of the 20 questions (a leak test, a tool listing) are skipped and listed.  The full chat
is kept in desktop_transcripts/ as evidence.  No answer key is read and nothing is scored.

    python record_chat_alexis.py chat.md --trial 1                 all questions found
    python record_chat_alexis.py chat.md --trial 1 --only 19 20    only these questions
    python record_chat_alexis.py chat.md --trial 1 --contaminated "Read"   Claude used Read
"""

import argparse
import csv
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if not (HERE / "desktop_answers_alexis.csv").exists():      # run from Downloads, say
    HERE = Path.home() / "ai-physics-alexis" / "hw8"
SHEET = HERE / "desktop_answers_alexis.csv"
QUESTIONS = HERE / "desktop_questions_alexis.md"
TRANSCRIPTS = HERE / "desktop_transcripts"
VID = re.compile(r"V-[0-9a-f]+-\d{3}-[0-9a-f]{12}")


def norm(s):
    s = re.sub(r"^\s*>\s?", "", s, flags=re.M)
    return re.sub(r"\W+", " ", s).strip().lower()


RAW = {}          # question number -> its full text as written in the question sheet


def questions():
    """(number, id, normalised question text without the format sentence)."""
    text = QUESTIONS.read_text()
    out = []
    for m in re.finditer(r"^## (\d+)\. `([^`]+)`\n\n(.+?)(?=\n## |\Z)", text, flags=re.M | re.S):
        q = m.group(3).split("End your reply with one line of JSON")[0]
        RAW[int(m.group(1))] = m.group(3).strip()
        out.append((int(m.group(1)), m.group(2), norm(q)))
    return out


def blocks(chat):
    parts = re.split(r"^## (You|Claude)\s*$", chat, flags=re.M)
    seq = [(parts[i], parts[i + 1]) for i in range(1, len(parts) - 1, 2)]
    pairs = []
    for i, (who, body) in enumerate(seq):
        if who == "You":
            reply = next((b for w, b in seq[i + 1:i + 2] if w == "Claude"), "")
            pairs.append((body, reply))
    return pairs


def plain_blocks(chat, qs):
    """A chat copied as plain text (no ## You / ## Claude markers): find each question's
    full text in it; the reply is everything up to the next question found."""
    flat = chat.replace("\u201c", '"').replace("\u201d", '"').replace("\r", "")
    flat = re.sub(r"[ \t\u00a0]+", " ", flat)
    hits, missing = [], []
    for n, qid, _ in qs:                 # exact matches first
        key = " ".join(RAW[n].split()).split(" End your reply")[0]
        i = flat.find(key)
        (hits.append((i, n)) if i >= 0 else missing.append((n, key)))
    taken = {i for i, _ in hits}
    from difflib import SequenceMatcher
    for n, key in missing:               # small paste typos: compare only at places where a
        best = (0.0, -1)                 # question starts that no other question matched exactly
        for m in re.finditer(re.escape(key[:40]), flat):
            j = m.start()
            if j in taken:
                continue
            best = max(best, (SequenceMatcher(None, key, flat[j:j + len(key) + 5]).ratio(), j))
        if best[0] >= 0.97:
            hits.append((best[1], n))
            taken.add(best[1])
            print(f"   (question {n} matched despite small differences: similarity {best[0]:.2f})")
    hits.sort()
    out = []
    for k, (i, n) in enumerate(hits):
        qend = flat.find("\n", i)
        qend = len(flat) if qend < 0 else qend
        nxt = hits[k + 1][0] if k + 1 < len(hits) else len(flat)
        out.append((flat[i:qend], flat[qend:nxt]))
    return out


def last_json(text):
    for line in reversed(text.strip().splitlines()):
        line = re.sub(r"^\s*>\s?", "", line)
        for m in reversed(list(re.finditer(r"\{[^{}]*\"value\"[^{}]*\}", line))):
            try:
                return json.loads(m.group(0))
            except json.JSONDecodeError:
                continue
    return None


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    ap.add_argument("chat", help="the chat as a text file, or 'clipboard' to copy it after starting")
    ap.add_argument("--trial", type=int, required=True, choices=[1, 2, 3])
    ap.add_argument("--only", type=int, nargs="+", help="record only these question numbers")
    ap.add_argument("--contaminated", default="",
                    help="tool(s) other than cats-tilt that Claude used in this chat, e.g. Read")
    ap.add_argument("--note", default="", help="a note added to every row of this chat")
    ap.add_argument("--flag", action="append", default=[], metavar="N=TEXT",
                    help="a note for question N only; start TEXT with CONTAMINATED: if Claude used a "
                         "non-cats-tilt tool for it (that trial then fails)")
    ap.add_argument("--overwrite", action="store_true", help="replace rows already filled")
    a = ap.parse_args()

    if a.chat == "clipboard":
        import subprocess
        input("Now go to Claude Desktop, copy the WHOLE chat, come back here and press Enter... ")
        chat = subprocess.run(["pbpaste"], capture_output=True, text=True).stdout
        saved = Path.home() / "Downloads" / f"chat_trial{a.trial}_{'-'.join(map(str, a.only)) if a.only else 'all'}.txt"
        saved.write_text(chat)
        print(f"saved the chat to {saved} ({len(chat)} characters)")
        if "cats-tilt" not in chat:
            sys.exit("the clipboard does not look like the chat (no 'cats-tilt' in it): copy the chat and run again")
    else:
        chat = Path(a.chat).read_text()
    qs = questions()
    with open(SHEET, newline="") as f:
        rows = list(csv.DictReader(f))
    filled, skipped = [], []
    pairs = blocks(chat) if re.search(r"^## (You|Claude)\s*$", chat, flags=re.M) else plain_blocks(chat, qs)
    for body, reply in pairs:
        nb = norm(body)
        match = next(((n, qid) for n, qid, qt in qs if qt and qt in nb), None)
        if match is None:          # small paste typos: take the closest question if it is close
            from difflib import SequenceMatcher
            nb_q = nb.split("end your reply with one line of json")[0]
            score, n, qid = max((SequenceMatcher(None, qt, nb_q).ratio(), n, qid) for n, qid, qt in qs)
            if score >= 0.9:
                match = (n, qid)
                print(f"   (question {n} matched despite small differences: similarity {score:.2f})")
        if match is None:
            skipped.append(" ".join(body.split())[:70])
            continue
        n, qid = match
        if a.only and n not in a.only:
            continue
        ans = last_json(reply)
        vids = sorted(set(VID.findall(reply)), key=reply.index)
        row = next(r for r in rows if r["id"] == qid and r["trial"] == str(a.trial))
        if row["value"].strip() and not a.overwrite:
            sys.exit(f"question {n} trial {a.trial} is already recorded; use --overwrite to replace it")
        flags = dict(f.split("=", 1) for f in a.flag)
        notes = [x for x in (f"CONTAMINATED: used non-cats-tilt tool(s): {a.contaminated}"
                             if a.contaminated else "", flags.get(str(n), ""), a.note) if x]
        if any(x.startswith("CONTAMINATED") for x in notes[1:]):      # keep it first for the scorer
            notes.sort(key=lambda x: not x.startswith("CONTAMINATED"))
        value = "no answer" if ans is None else ans.get("value", "")
        row.update(value=str(value), unit=str((ans or {}).get("unit", "")),
                   verification_ids=" ".join(vids), notes="; ".join(notes))
        filled.append((n, qid, row["value"], len(vids)))
    with open(SHEET, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["id", "trial", "value", "unit", "verification_ids", "notes"])
        w.writeheader()
        w.writerows(rows)
    TRANSCRIPTS.mkdir(exist_ok=True)
    tag = "_q" + "-".join(map(str, a.only)) if a.only else ""
    (TRANSCRIPTS / f"chat_trial{a.trial}{tag}.md").write_text(chat)
    for n, qid, v, k in sorted(filled):
        print(f"question {n:2d}  {qid:34s} value {v!s:16s} {k} verification ID(s)")
    if skipped:
        print("not one of the 20 questions, skipped:")
        for s in skipped:
            print("   ", s)
    done = sum(1 for r in rows if r["value"].strip())
    print(f"recorded {len(filled)} answers for trial {a.trial}; {done} of {len(rows)} rows filled")


if __name__ == "__main__":
    main()
