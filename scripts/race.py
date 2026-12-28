#!/usr/bin/env python3
"""The same command by the Rust original and by this port, side by side, with the clock on both.

    scripts/race.py KUBECONFIG [COMMAND...]        default: problems

Both answers are compared byte for byte (ages may differ by the second between the two). The time is the median of 15 runs,
taken in turns. Needs target/rust/nauvi (scripts/setup.sh) and target/nauvi (scripts/app.sh)."""
import os, random, re, shutil, statistics, subprocess, sys, tempfile, textwrap, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WHO = (("Rust", f"{ROOT}/target/rust/nauvi", "\x1b[33m"), ("Blood", f"{ROOT}/target/nauvi", "\x1b[31m"))
ROUNDS = 15


def main(kubeconfig, *command):
    command = command or ("problems",)
    for _, path, _ in WHO:
        if not os.path.exists(path):
            sys.exit(f"{path} is missing: run scripts/setup.sh and scripts/app.sh")
    tty = sys.stdout.isatty()
    paint = lambda code, s: f"{code}{s}\x1b[0m" if tty else s
    with tempfile.TemporaryDirectory() as home:
        env = {"HOME": home, "PATH": "/usr/bin:/bin", "TERM": "dumb"}

        def once(path):
            start = time.perf_counter()
            r = subprocess.run([path, "--kubeconfig", os.path.abspath(kubeconfig), *command], env=env, capture_output=True, text=True, stdin=subprocess.DEVNULL)
            return (time.perf_counter() - start) * 1000, f"{r.stdout}{r.stderr}", r.returncode

        took, said = {n: [] for n, _, _ in WHO}, {}
        for path in (WHO[0][1], WHO[1][1]):  # the first start of a file is slower: macOS checks it
            once(path)
        for _ in range(ROUNDS):
            for name, path, _ in random.sample(WHO, 2):
                ms, *said[name] = once(path)
                took[name].append(ms)
    ms = {n: statistics.median(t) for n, t in took.items()}
    width = shutil.get_terminal_size((150, 40)).columns
    half = (width - 3) // 2
    print(paint("\x1b[1m", f"$ nauvi {' '.join(command)}"))
    print(" │ ".join(paint(c, f"{n}  {ms[n]:.1f} ms".ljust(half)) for n, _, c in WHO))
    print("─" * (half + 1) + "┼" + "─" * (half + 1))
    wrap = lambda s: [w for l in s.splitlines() for w in (textwrap.wrap(l, half, drop_whitespace=False, subsequent_indent="  ") or [""])]
    left, right = wrap(said["Rust"][0]), wrap(said["Blood"][0])
    for i in range(min(max(len(left), len(right)), 40)):
        print(" │ ".join((side[i] if i < len(side) else "").ljust(half) for side in (left, right)))
    print()
    top = max(ms.values())
    for n, _, c in WHO:
        print(f"{n:6}{paint(c, '█' * max(1, round(ms[n] / top * (width - 24))))} {ms[n]:.1f} ms")
    ages = lambda s: re.sub(r"\b\d+[smhd](\d+[smh])?( \d+[smh])?\b|\d+ times", "AGE", s)
    same = said["Rust"] == said["Blood"]
    near = said["Rust"][1] == said["Blood"][1] and ages(said["Rust"][0]) == ages(said["Blood"][0])
    a, b = ms["Rust"], ms["Blood"]
    print(f"\n{'The same answer, byte for byte.' if same else 'The same answer but for the ages.' if near else 'THE ANSWERS DIFFER.'} "
          f"{'Blood' if b < a else 'Rust'} was first, {max(a, b) / min(a, b):.1f} times as fast (median of {ROUNDS}).")
    return 0 if near or same else 1


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]) if len(sys.argv) > 1 else __doc__)
