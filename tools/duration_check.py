# [UPDATED v1.0] duration_check.py - Claude Code Stop hook: sends a reply back when it says how long
# something took or will take ("took two hours", "an hour ago", "will take 2-3 days") with nothing to back it:
# no clock time, no date, no estimate id, and no plain "no measured basis" in the same paragraph. The reason
# it gives Claude holds the real times, read from this session's transcript: now, when the current request
# began, how much of it was work (waits for the user left out), the request before it, the session start.
# Claude then restates the figure from those times, or says it has none.
# Never blocks twice in a row (stop_hook_active) and never fails the session: any error lets the turn end.
# Off: create the file duration-check.off in ~/.claude/ai-time-estimator/, or set
# AI_TIME_ESTIMATOR_DURATION_CHECK=off.
from __future__ import annotations

import json
import os
import re
import sys
import time
from pathlib import Path

import cc_log

OFF_FILE = "duration-check.off"
OFF_ENV = "AI_TIME_ESTIMATOR_DURATION_CHECK"

NUM = (r"(?:\d+(?:[.,]\d+)?(?:\s*(?:-|–|to)\s*\d+(?:[.,]\d+)?)?|an?|one|two|three|four|five|six|seven|eight|"
       r"nine|ten|eleven|twelve|fifteen|twenty|thirty|forty|forty-five|fifty|sixty|ninety|a few|few|several|"
       r"many|a couple(?: of)?|couple of|half an?|an? (?:hour|day) and a half)")
# No seconds: a figure that small is read off tool output or a setting, not guessed (checked on 5,700 replies).
UNIT = r"(?:minutes?|mins?|hours?|hrs?|days?|weeks?|months?)"
HUNIT = r"(?:דקה|דקות|רבע שעה|חצי שעה|שעה|שעות|שעתיים|יום|ימים|יומיים|שבוע|שבועות|שבועיים|חודש|חודשים)"
PHRASES = [re.compile(p, re.IGNORECASE) for p in (
    rf"\b{NUM}\s+(?:more\s+)?{UNIT}\s+ago\b",                                     # an hour ago
    rf"\b(?:in|over|during|for|within)\s+the\s+(?:last|past)\s+(?:{NUM}\s+)?{UNIT}\b",  # in the last two hours
    rf"\b(?:took|takes|take|taking|spent|spend|spending|lasted|lasts|worked|working|ran|running|been)\b"
    rf"[^.\n]{{0,30}}?\b{NUM}\s+{UNIT}\b",                                         # took about two hours
    rf"\b(?:about|around|roughly|approximately|approx\.?|nearly|almost|within|under|over|~)\s*{NUM}\s+{UNIT}\b",
    r"\b(?:for|took|takes|take|taking|spent|lasted)\s+(?:hours|days|weeks|months)\b",  # for days, took hours
    rf"\b(?:a few|several|many|a couple of)\s+{UNIT}\b",                           # a few hours
    rf"(?<!\w)לפני\s+(?:\S+\s+)?[כ]?-?{HUNIT}(?!\w)",                               # לפני שעה
    rf"(?<!\w)(?:לקח\w*|ייקח\w*|יקח\w*|יימשך|יימשכו|נמשך\w*|עבדתי|עבדנו)[^.\n]{{0,30}}?{HUNIT}(?!\w)",
    rf"(?<!\w)(?:בערך|בסביבות|כמעט|תוך|במשך)\s+(?:\S+\s+)?{HUNIT}(?!\w)",           # בערך שעתיים
    rf"(?<!\w)כ-?(?:דקה|רבע שעה|חצי שעה|שעה|שעתיים|יומיים|שבוע|שבועיים|חודש)(?!\w)",  # כשעתיים (not כיום)
    rf"(?<!\w)ב?-?{HUNIT}\s+(?:ה)?אחרונ(?:ה|ות|ים)(?!\w)",                         # בשעתיים האחרונות
)]
BASIS = re.compile(
    r"(?<![\d:])(?:[01]?\d|2[0-3]):[0-5]\d(?![\d])"          # a clock time
    r"|\b\d{4}-\d{2}-\d{2}\b"                                # a date
    r"|\bE\d{8}-\d{6}-[0-9a-f]{3}\b"                         # an estimate id
    r"|no measured basis|not measured|unmeasured|no timestamps?"
    r"|אין בסיס מדוד|לא נמדד",
    re.IGNORECASE)
CODE_BLOCK = re.compile(r"```.*?```", re.DOTALL)
INLINE = re.compile(r"`[^`\n]*`|\"[^\"\n]*\"|“[^”\n]*”")


def is_off() -> bool:
    return (os.environ.get(OFF_ENV, "").strip().lower() in ("0", "off", "false", "no")
            or (cc_log.DATA_DIR / OFF_FILE).exists())


def unbacked(text: str) -> list[str]:
    """Duration phrases whose paragraph carries no basis. Code, inline code, quoted text and quoted lines
    (> ...) are left out: they quote someone else or show data, they do not state a figure."""
    found: list[str] = []
    for para in re.split(r"\n\s*\n", CODE_BLOCK.sub("\n", text)):
        if BASIS.search(para):
            continue
        prose = "\n".join(line for line in para.splitlines() if not line.lstrip().startswith(">"))
        prose = INLINE.sub(" ", prose)
        spans = sorted((m.span() for rx in PHRASES for m in rx.finditer(prose)), key=lambda s: (s[0], -s[1]))
        end = -1
        for start, stop in spans:  # overlapping matches of one spot: keep the longest, first
            if start < end:
                continue
            end = stop
            phrase = " ".join(prose[start:stop].split())
            if phrase not in found:
                found.append(phrase)
    return found


def last_reply(hook: dict) -> str:
    text = hook.get("last_assistant_message")
    if isinstance(text, str) and text.strip():
        return text
    path = hook.get("transcript_path")
    if not path or not Path(path).exists():
        return ""
    parts: list[str] = []
    for line in reversed(Path(path).read_text(encoding="utf-8", errors="replace").splitlines()):
        try:
            obj = json.loads(line)
        except ValueError:
            continue
        if not isinstance(obj, dict):
            continue
        if obj.get("type") == "user":
            break
        if obj.get("type") == "assistant":
            content = (obj.get("message") or {}).get("content")
            if isinstance(content, list):
                parts[:0] = [b.get("text", "") for b in content if isinstance(b, dict) and b.get("type") == "text"]
    return "\n".join(parts)


def clock(ts: float, now: float) -> str:
    same_day = time.localtime(ts)[:3] == time.localtime(now)[:3]
    return time.strftime("%H:%M" if same_day else "%Y-%m-%d %H:%M", time.localtime(ts))


def minutes(seconds: float) -> str:
    m = max(0, round(seconds / 60))
    return f"{m} min" if m < 120 else f"{m // 60} h {m % 60} min"


def event_time(event: dict) -> float:
    return event["end"] if event["kind"] == "turn" else event["ts"]


def facts(transcript: Path, now: float) -> list[str]:
    """The times a figure about this session can come from."""
    import compare
    events = cc_log.load_streams(transcript).get("main", {}).get("events", [])
    lines = [f"Now: {clock(now, now)}."]
    reqs = compare.requests(events)
    if reqs:
        cur = reqs[-1]
        work = compare.measure(events, [], cur["start"], now)
        lines.append(f"The user's current request was sent at {clock(cur['start'], now)}, "
                     f"{minutes(now - cur['start'])} ago; work on it so far: {work['active_min']:.0f} min "
                     f"(waits for the user left out).")
        if len(reqs) > 1:
            prev = reqs[-2]
            done = max((t for t in map(event_time, events) if prev["start"] <= t <= prev["until"]),
                       default=prev["start"])
            lines.append(f"The request before it: sent {clock(prev['start'], now)}, last reply {clock(done, now)}.")
    if events:
        lines.append(f"This session started at {clock(min(map(event_time, events)), now)}.")
    return lines


def reason(phrases: list[str], transcript: Path | None, now: float) -> str:
    said = "; ".join(f'"{p}"' for p in phrases[:5])
    out = [f"Your reply states a duration or a relative time with nothing to back it: {said}.",
           "A time figure must come from a timestamp or a measured estimate, not from impression. "
           "Rewrite that sentence:"]
    try:
        out += ["- " + line for line in (facts(transcript, now) if transcript else [])]
    except Exception:  # noqa: BLE001 - the times are a help; the rule stands without them
        pass
    out += ["- For past work: compute it from these times (or other timestamps you have), and put the clock "
            "time or date next to the figure.",
            "- For work still to do: ask the time-estimator agent (or /estimate-here) and quote its answer.",
            "- No timestamp at all: say there is no measured basis instead of giving a number.",
            "Keep the rest of the reply as it was."]
    return "\n".join(out)


def main() -> None:
    try:
        hook = json.loads(sys.stdin.read() or "{}")
        if hook.get("stop_hook_active") or is_off():
            return
        phrases = unbacked(last_reply(hook))
        if not phrases:
            return
        path = hook.get("transcript_path")
        transcript = Path(path) if path and Path(path).exists() else None
        print(json.dumps({"decision": "block", "reason": reason(phrases, transcript, time.time())}))
    except Exception:  # noqa: BLE001 - a Stop hook must never break the session
        return


if __name__ == "__main__":
    main()
