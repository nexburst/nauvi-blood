#!/usr/bin/env python3
"""Writes win/parts.blood: the parts of the window and how messages, jobs, events and keys reach them.
Run it after adding a part to PARTS."""
import pathlib
# In the order they see a shortcut: what covers the others comes first.
PARTS = ["act", "prefs", "fleet", "rail", "dock", "panel", "packs", "vulns", "home", "fwd", "sheet"]
cap = lambda p: p[0].upper() + p[1:]
o = ["/// The parts of the window. Written by scripts/wire.py, not by hand.", "namespace win", ""]
o += ["pub struct Parts {"] + [f"    {p}: {p}.State = {p}.State {{}}" for p in PARTS] + ["}", ""]
o += ["pub enum PartMsg {"] + [f"    {cap(p)} {{ m: {p}.Msg }}" for p in PARTS] + ["}", ""]
o += ["pub enum PartJob {"] + [f"    {cap(p)} {{ j: {p}.Job }}" for p in PARTS] + ["}", ""]
o += ["fn run_part(move job: PartJob, d: desk.Desk, at: front.At, say: (move PartMsg) -> ()) needs { kube.Online, std.tasks.Tasks, pty.PtySys, std.os.Libc } {", "    match move job {"]
o += [f"        .{cap(p)} {{ j }} => {p}.run(move j, d, at, {{ move m => say(.{cap(p)} {{ m: move m }}) }})" for p in PARTS] + ["    }", "}", ""]
A = lambda p, call, ind="    ": [f"{ind}let o = front.Out.new<{p}.Msg, {p}.Job>()", f"{ind}{call}",
    f"{ind}out.adopt(\"{p}\", move o, {{ move m => .{cap(p)} {{ m: move m }} }}, {{ move j => .{cap(p)} {{ j: move j }} }})"]
for p in PARTS:
    o += [f"fn on_{p}(mut s: Parts, move m: {p}.Msg, c: front.Ctx, mut out: front.Out<PartMsg, PartJob>) {{"] + A(p, f"{p}.on(mut s.{p}, move m, c, mut o)") + ["}", ""]
    o += [f"fn tell_{p}(mut s: Parts, e: front.Event, c: front.Ctx, mut out: front.Out<PartMsg, PartJob>) {{"] + A(p, f"{p}.tell(mut s.{p}, e, c, mut o)") + ["}", ""]
    o += [f"fn key_{p}(mut s: Parts, k: front.Command, ix: u64, c: front.Ctx, mut out: front.Out<PartMsg, PartJob>) -> bool {{"] + A(p, f"let took = {p}.key(mut s.{p}, k, ix, c, mut o)") + ["    took", "}", ""]
o += ["fn on_part(mut s: Parts, move m: PartMsg, c: front.Ctx, mut out: front.Out<PartMsg, PartJob>) {", "    match move m {"]
o += [f"        .{cap(p)} {{ m }} => on_{p}(mut s, move m, c, mut out)" for p in PARTS] + ["    }", "}", ""]
o += ["fn tell_parts(mut s: Parts, e: front.Event, c: front.Ctx, mut out: front.Out<PartMsg, PartJob>) {"] + [f"    tell_{p}(mut s, e, c, mut out)" for p in PARTS] + ["}", ""]
o += ["/// Offers a shortcut to the parts until one takes it.", "fn key_parts(mut s: Parts, k: front.Command, ix: u64, c: front.Ctx, mut out: front.Out<PartMsg, PartJob>) -> bool {"]
o += [f"    if key_{p}(mut s, k, ix, c, mut out) {{ return true }}" for p in PARTS] + ["    false", "}", ""]
ASK = [("dock", "open", "pane: front.Pane", "pane"), ("act", "ask", "action: res.ActionId, targets: Vec<front.Target>", "action, targets"), ("act", "create", "yaml: str", "yaml"),
       ("fwd", "ask", "target: front.Target, port: str", "target, port"), ("prefs", "palette", "query: str", "query"), ("prefs", "preferences", "section: str", "section"),
       ("prefs", "ask_ai", "target: Option<front.Target>", "target"), ("prefs", "help", "item: front.HelpItem", "item"), ("fleet", "settings", "id: str", "id"), ("rail", "hide", "id: str", "id"),
       ("packs", "install_metrics", "addon: str", "addon")]
for p, f, sig, args in ASK:
    o += [f"fn {p}_{f}(mut s: Parts, {sig}, c: front.Ctx, mut out: front.Out<PartMsg, PartJob>) {{"] + A(p, f"{p}.{f}(mut s.{p}, {args}, c, mut o)") + ["}", ""]
for p in PARTS:
    slots = {"rail": ["head", "side", "foot", "over"], "dock": ["draw", "over"], "sheet": ["toolbar", "draw", "over"]}.get(p, ["banner", "draw", "side", "over"])
    for s in slots:
        o += [f"fn {s}_{p}(s: Parts, c: front.Ctx, mut v: ui.View<PartMsg>) {{ v.scope(\"{p}\", {{ move m => .{cap(p)} {{ m: move m }} }}) {{ mut v => {p}.{s}(s.{p}, c, mut v) }} }}"]
o += [""]
pathlib.Path(__file__).parent.parent.joinpath("win/parts.blood").write_text("\n".join(o))
