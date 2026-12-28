#!/usr/bin/env python3
"""The same command by the Rust original and by this port, side by side, with the clock on both.

    scripts/race.py KUBECONFIG [COMMAND...]        default: problems

Both answers are compared byte for byte (ages may differ by the second between the two). The time is the median of 15 runs,
taken in turns: in a terminal the bars run while it measures. Both run the command 16 times, so commands that
change something, or never end, are refused. Needs target/rust/nauvi (scripts/setup.sh) and target/nauvi (scripts/app.sh)."""
import os, random, re, shutil, statistics, subprocess, sys, tempfile, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WHO = (("Rust", f"{ROOT}/target/rust/nauvi", "\x1b[33m"), ("Blood", f"{ROOT}/target/nauvi", "\x1b[31m"))
ROUNDS = 15
MOST = 40


# Commands that change something, wait for keys or go on for ever.
NOT_RACED = {"scale", "restart", "trigger", "suspend", "resume", "cordon", "uncordon", "drain", "evict", "delete", "apply", "exec", "attach", "debug", "node-shell", "port-forward", "watch", "mcp", "show", "-f", "--follow"}


def main(kubeconfig, *command):
    command = command or ("problems",)
    if no := [w for w in command if w in NOT_RACED]:
        sys.exit(f"{no[0]} is not raced: both programs run the command {ROUNDS + 1} times, so it has to be one that only reads and ends")
    if not os.path.isfile(kubeconfig):
        sys.exit(f"{kubeconfig} is not a file: the first argument is a kubeconfig")
    for _, path, _ in WHO:
        if not os.path.exists(path):
            sys.exit(f"{path} is missing: run scripts/setup.sh and scripts/app.sh")
    tty = sys.stdout.isatty()
    paint = lambda code, s: f"{code}{s}\x1b[0m" if tty else s
    width = shutil.get_terminal_size((150, 40)).columns
    half = (width - 3) // 2
    took, said = {n: [] for n, _, _ in WHO}, {}

    def bars():
        now = {n: statistics.median(t) for n, t in took.items()}
        erase = "\x1b[K" if tty else ""
        return "".join(f"{n:6}{paint(c, '█' * max(1, round(now[n] / max(now.values()) * (width - 24))))} {now[n]:.1f} ms{erase}\n" for n, _, c in WHO)

    with tempfile.TemporaryDirectory() as home:
        env = {"HOME": home, "PATH": "/usr/bin:/bin", "TERM": "dumb"}

        def once(path):
            start = time.perf_counter()
            r = subprocess.run([path, "--kubeconfig", os.path.abspath(kubeconfig), *command], env=env, capture_output=True, text=True, stdin=subprocess.DEVNULL)
            return (time.perf_counter() - start) * 1000, f"{r.stdout}{r.stderr}", r.returncode

        for path in (WHO[0][1], WHO[1][1]):  # the first start of a file is slower: macOS checks it
            once(path)
        if tty:
            print("\n")
        for _ in range(ROUNDS):
            for name, path, _ in random.sample(WHO, 2):
                ms, *said[name] = once(path)
                took[name].append(ms)
            if tty:
                print("\x1b[2A" + bars(), end="", flush=True)
    if tty:
        print("\x1b[2A\x1b[J", end="")
    ms = {n: statistics.median(t) for n, t in took.items()}
    print(paint("\x1b[1m", f"$ nauvi {' '.join(command)}"))
    ages = lambda s: re.sub(r"\b\d+[smhd](\d+[smh])?( \d+[smh])?\b|\d+ times", "AGE", s)
    same = said["Rust"] == said["Blood"]
    near = said["Rust"][1] == said["Blood"][1] and ages(said["Rust"][0]) == ages(said["Blood"][0])
    cut = lambda l, w: l if len(l) <= w else l[: w - 1] + "…"
    left, right = said["Rust"][0].splitlines(), said["Blood"][0].splitlines()
    if same or near:  # one answer: once, as wide as the terminal
        print("\n".join(cut(l, width) for l in right[:MOST]))
        if len(right) > MOST:
            print(f"… {len(right) - MOST} more lines, compared too")
    else:
        print(" │ ".join(paint(c, f"{n}  {ms[n]:.1f} ms".ljust(half)) for n, _, c in WHO))
        print("─" * (half + 1) + "┼" + "─" * (half + 1))
        lines = max(len(left), len(right))
        for i in range(min(lines, MOST)):
            print(" │ ".join(cut(l, half).ljust(half) for l in (side[i] if i < len(side) else "" for side in (left, right))))
        if lines > MOST:
            print(f"… {lines - MOST} more lines on each side, compared too")
    refused = same and said["Rust"][1]
    print("\n" + ("" if refused else bars()), end="")
    a, b = ms["Rust"], ms["Blood"]
    if refused:
        print(f"No race: both refused it with the same words and exit code {said['Rust'][1]}.")
        return 1
    print(f"\n{'The same answer, byte for byte.' if same else 'The same answer but for the ages.' if near else 'THE ANSWERS DIFFER.'} "
          f"{'Blood' if b < a else 'Rust'} was first, {max(a, b) / min(a, b):.1f} times as fast (median of {ROUNDS}).")
    return 0 if near or same else 1


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]) if len(sys.argv) > 1 and sys.argv[1] not in ("-h", "--help") else __doc__)
