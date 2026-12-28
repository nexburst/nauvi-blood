#!/usr/bin/env python3
"""Checks scripts/parity.table against the original's source and writes PARITY.md.

    scripts/parity_table.py NAUVI_SOURCE

Fails when a module or a desktop command of the original is not listed, or a listed file is not here."""
import os, re, sys

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))


def table(path):
    rows = {}
    for line in open(path):
        if line.strip() and not line.startswith("#"):
            name, rest = line.strip().split(" -> ", 1)
            files, _, remark = rest.partition(" | ")
            rows[name] = ([f for f in files.split() if f != "-"], remark)
    return rows


def check(what, wanted, rows):
    bad = [f"{what} {n} is not listed" for n in sorted(wanted - rows.keys())]
    bad += [f"{what} {n} is listed but the original has none" for n in sorted(rows.keys() - wanted)]
    bad += [f"{what} {n}: no file {f}" for n, (files, _) in rows.items() for f in files if not os.path.exists(f)]
    bad += [f"{what} {n}: neither a file nor a reason" for n, (files, remark) in rows.items() if not files and not remark]
    return bad


def md(head, rows):
    out = [f"| {head} | Here | Remark |", "|---|---|---|"]
    return out + [f"| `{n}` | {', '.join(f'`{f}`' for f in files) or '-'} | {remark} |" for n, (files, remark) in rows.items()]


source = sys.argv[1]
modules = {os.path.relpath(os.path.join(d, f), f"{source}/src") for d, _, fs in os.walk(f"{source}/src") for f in fs if f.endswith(".rs") and "tests" not in f}
rows = table("scripts/parity.table")
bad = check("module", modules, rows)
text = ["# What is ported", "", "Written by `scripts/parity_table.py`, which fails when something of the original is missing here. The reference is nauvi v0.5.0.", "",
        "## Core library, command line and MCP server", "", *md("Module of `src/`", rows), ""]
if os.path.exists("scripts/parity-desktop.table"):
    listed = open(f"{source}/desktop/src/commands/mod.rs").read().split("collect_commands![", 1)[1].split("]", 1)[0]
    commands = set(re.findall(r"([a-z_0-9]+(?:::[a-z_0-9]+)+)", listed))
    rows = table("scripts/parity-desktop.table")
    bad += check("command", commands, rows)
    text += ["## Desktop commands", "", *md("Command of `desktop/src/commands/`", rows), ""]
if bad:
    sys.exit("\n".join(bad))
text += [open("scripts/parity-notes.md").read()]
open("PARITY.md", "w").write("\n".join(text))
print(f"{len(modules)} modules listed")
