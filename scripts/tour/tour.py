"""tour.py OUT SCENE [--scout]   writes OUT/steps (for --play) and OUT/frames.tsv: per picture the pointer, whether it is pressed, the key
shown and the caption. film.swift puts them together, at the times the pictures were really taken. --scout: one picture per stop."""
import sys
out, scout = sys.argv[1], "--scout" in sys.argv
steps, rows = [], []
at, says, badge, left = [640.0, 420.0], "", "", 0
FPS = 13.5  # what the app manages while it writes a 2560x1600 PNG for each

def shot(down=0):
    global left, badge
    left -= 1
    if left <= 0: badge = ""
    steps.append(f"shot {out}/f/{len(rows):05}.png")
    rows.append(f"{at[0]:.1f}\t{at[1]:.1f}\t{down}\t{badge}\t{says}")
def hold(s):
    if scout: steps.append(f"wait {int(s * 1000)}"); shot(); return
    for _ in range(max(1, round(s * FPS))): shot()
def say(t): global says; says = t
def go(x, y, s=0.55):
    x0, y0 = at; n = 1 if scout else max(2, round(s * 10))
    for i in range(1, n + 1):
        t = i / n; e = t * t * (3 - 2 * t)
        at[:] = [x0 + (x - x0) * e, y0 + (y - y0) * e]
        steps.append(f"move {at[0]:.1f} {at[1]:.1f}")
        if not scout: shot()
def click(x, y, after=0.8, how="click"):
    go(x, y); steps.append(f"{how} {x} {y}")
    if not scout: shot(1); shot(1)
    hold(after)
def key(k, show="", after=0.5):
    global badge, left
    if show: badge, left = show, 14
    steps.append(f"key {k}"); hold(after)
def text(t, after=0.5):
    if scout: steps.append(f"text {t}")
    else:
        for w in t.replace(" ", "\0 ").split("\0"):  # a step cannot end in a space: it is typed with the letter after it
            for c in ([w[:2], *w[2:]] if w[0] == " " else w): steps.append(f"text {c}"); shot()
    hold(after)
def wheel(x, y, dy, s=1.0):
    go(x, y, 0.3); n = 1 if scout else round(s * 10)
    for _ in range(n):
        steps.append(f"wheel {x} {y} {dy / n:.1f}")
        if not scout: shot()
    hold(0.4)
def palette(q, after=1.2):
    key("cmd+k", "⌘ K", 0.3); text(q, 0.6); key("enter", "↩", after)

def tap(path, after=0.8): steps.append(f"tap {path}"); hold(after)
def chime(): steps.append("# chime")  # for sound.swift; the app skips it
def off(*more):  # before the film starts
    for m in more: steps.extend([m, "quiet"])
def to(q, wait=1200): off("key cmd+k", f"text {q}", "key enter", f"wait {wait}")

steps += ["size 1280 800", "wait 2500", "quiet", "move 640 420"]
exec(open(__file__.replace("tour.py", "story.py")).read())
globals()[sys.argv[2]]()
open(f"{out}/steps", "w").write("\n".join(steps) + "\n")
open(f"{out}/frames.tsv", "w").write("\n".join(rows) + "\n")
print(len(rows), "pictures")
