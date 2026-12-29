"""Writes bench/results/README.md from bench/results/*.json: every number, wins and losses alike.

    python3 bench/report.py"""
import json, os, platform, subprocess

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")


def load(name):
    path = f"{HERE}/{name}.json"
    return json.load(open(path)) if os.path.exists(path) else None


def num(x):
    return f"{x:,.0f}" if x >= 100 else f"{x:.1f}" if x >= 10 else f"{x:.2f}"


def line(label, r, unit):
    better = "Blood" if r["high"] < 0.97 else "Rust" if r["low"] > 1.03 else "even"
    return f"| {label} | {num(r['rust'])} {unit} | {num(r['blood'])} {unit} | {r['ratio']:.2f} ({r['low']:.2f} to {r['high']:.2f}) | {better} | {r['control']:.2f} |"


HEAD = "| | Rust | Blood | Blood ÷ Rust | Better | Rust ÷ Rust |\n|---|--:|--:|--:|---|--:|"
WATCH = (("discover", "connect and discover", "ms"), ("rows", "then the first rows", "ms"), ("burst", "20,000 changes", "ms"), ("cpu", "CPU of all of it", "ms"), ("footprint", "memory after it", "MB"))
APP = (("window", "start until the window is on the screen", "ms"), ("table", "start until all is still", "ms"), ("table cpu", "CPU until then", "ms"), ("memory", "memory then", "MB"),
       ("idle cpu", "CPU per second at rest", "ms"), ("changes", "20,000 changes", "ms"), ("changes cpu", "CPU for them", "ms"), ("memory after", "memory after them", "MB"))


def main():
    chip = subprocess.run(["sysctl", "-n", "machdep.cpu.brand_string"], capture_output=True, text=True).stdout.strip()
    out = ["# Benchmark results", "",
           f"nauvi v0.5.0 in Rust against this port in Blood 0.0.25, on one {chip} with macOS {platform.mac_ver()[0]}. Written by `bench/report.py`; [../README.md](../README.md) says how to run it again.", "",
           "Each number is a median. Both programs run in turns, in random order, and do the same work on the same input. In brackets: the 95% interval of the ratio. "
           "\"Better\" is \"even\" when the interval comes within 3% of 1. The last column is Rust against itself: it shows how far chance alone moves a ratio. \"MB\" is 1,048,576 bytes where it is memory and 1,000,000 where it is the size of a file.", ""]
    if core := load("core"):
        out += ["## 1. Core library", "", "The library alone, in one process, without network. The outputs are byte for byte the same.", "", HEAD]
        out += [line(f"{r['task']} {r['input']}", r["ms"], "ms") for r in core]
        out += ["", "Peak memory of the process:", "", HEAD, *(line(f"{r['task']} {r['input']}", r["rss"], "MB") for r in core), ""]
    if cli := load("cli"):
        s = cli["size"]
        out += ["## 2. Command line", "", f"Whole runs, from start to exit. The binary is {s['rust'] / 1e6:.1f} MB in Rust and {s['blood'] / 1e6:.1f} MB in Blood. \"kind\" is a real cluster on this machine, the rest a server with recorded answers.", ""]
        for f, title, unit in (("wall", "Time", "ms"), ("cpu", "CPU", "ms"), ("rss", "Peak memory", "MB")):
            out += [f"{title}:", "", HEAD, *(line(f"`{r['case']}`", r[f], unit) for r in cli["rows"]), ""]
    if forwards := load("forwards"):
        out += ["### 100 port-forwards at once", "",
                "One `nauvi port-forward` with 100 connections open, each of which has sent a text through an echo in a pod of the kind cluster and read it back. "
                "\"One each\" is a server that takes one connection per upgrade (or multiplexing turned off), \"shared\" puts them all on one.", "", HEAD]
        for r in forwards:
            where = f"{r['bytes']:,} bytes, {'one each' if r['case'] == 'off' else 'shared'}"
            out += [line(f"{where}: {label}", r[f], unit) for f, label, unit in (("wall", "time", "ms"), ("cpu", "CPU", "ms"), ("held", "memory with all open", "MB"), ("peak", "peak memory", "MB"))]
        out += [""]
    if backend := load("backend"):
        out += ["## 3. Backend of the app", "", "Without its window. The original writes each batch of rows as JSON for its web view, and that is in its time; the port has no second process to write for.", "", HEAD]
        for r in backend:
            if r["case"] == "idle":
                out += [line("one connected cluster at rest", r["first"], "MB"), line("each further cluster", r["each"], "MB")]
            else:
                out += [line(f"{r['case'].split()[1]} pods: {label}", r[f], unit) for f, label, unit in WATCH]
        out += [""]
    if app := load("app"):
        s = app["size"]
        out += ["## 4. The whole app with its window", "", f"The bundle is {s['rust'] / 1e6:.0f} MB in Rust and {s['blood'] / 1e6:.0f} MB in Blood. Memory and CPU count WebKit's processes for the app that started them. The CPU at rest is taken over 3 seconds; the port draws its window again only every 15 seconds while nothing on it moves (about 15 ms of CPU), which those 3 seconds may miss.", "", HEAD]
        out += [line(f"{r['case'].split()[1]} pods: {label}", r[f], unit) for r in app["rows"] for f, label, unit in APP]
        out += [""]
    open(f"{HERE}/README.md", "w").write("\n".join(out))


if __name__ == "__main__":
    main()
