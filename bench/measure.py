"""Runs programs in turns and compares what they cost."""
import os, random, statistics, time


def once(cmd, env, out="/dev/null"):
    """Wall and CPU milliseconds and peak memory (MB) of one run."""
    actions = [(os.POSIX_SPAWN_OPEN, 0, "/dev/null", os.O_RDONLY, 0),
               (os.POSIX_SPAWN_OPEN, 1, out, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644),
               (os.POSIX_SPAWN_OPEN, 2, "/dev/null", os.O_WRONLY, 0)]
    start = time.perf_counter()
    pid = os.posix_spawn(cmd[0], cmd, env, file_actions=actions)
    _, status, use = os.wait4(pid, 0)
    wall = time.perf_counter() - start
    return {"wall": wall * 1e3, "cpu": (use.ru_utime + use.ru_stime) * 1e3,
            "rss": use.ru_maxrss / (1 << 20 if os.uname().sysname == "Darwin" else 1 << 10),
            "code": os.waitstatus_to_exitcode(status)}


def turns(rounds, programs, run):
    """`run(program)` for every program in every round, in a new random order each round, so drift
    of the machine falls on all of them alike. The first round warms the caches and is not kept."""
    got = {p: [] for p in programs}
    for i in range(rounds + 1):
        for p in random.sample(programs, len(programs)):
            r = run(p)
            if i:
                got[p].append(r)
    return got


def ratio(ours, theirs):
    """The ratio of the medians and its 95% interval (bootstrap over runs)."""
    rng = random.Random(1)
    med = statistics.median
    boots = sorted(med(rng.choices(ours, k=len(ours))) / med(rng.choices(theirs, k=len(theirs))) for _ in range(1000))
    return med(ours) / med(theirs), boots[25], boots[974]


def summary(got, field, theirs="rust", ours="blood", control="rust again"):
    of = {p: [r[field] for r in runs] for p, runs in got.items()}
    mid, low, high = ratio(of[ours], of[theirs])
    row = {theirs: statistics.median(of[theirs]), ours: statistics.median(of[ours]), "ratio": mid, "low": low, "high": high}
    if control in of:
        row["control"] = statistics.median(of[control]) / statistics.median(of[theirs])
    return row
