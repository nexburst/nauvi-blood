# Porting the desktop app

Source: `desktop/src` (Tauri backend) and `desktop/ui-src/src` (Svelte UI) of nauvi v0.5.0. Here: one native program in Blood, no
web view. The bar is **1 to 1**: every view, dialog, menu, shortcut, text, colour, size and rule of the original, at 1280x800 in both
themes. Read `PORTING.md` first (commands, run rules, Blood gotchas); all of it holds here too.

## Packages

| Package | What |
|---|---|
| `look` | theme tokens, icons, controls, long lists. `gallery` shows them |
| `front` | the contract: `Ctx` (what a view reads), `Out` and `Want` (what it asks) |
| `desk` | the backend: `Desk`, shared by all threads. The commands of `desktop/src/commands/*` are functions on it |
| `sheet`, ... | one package per area of the UI, each with the four parts below |
| `win` | the window: loop, threads, top bar, sidebar, dock, footer, how the areas are wired |

## A view

```blood
pub struct State { .. }                      // what it remembers
pub enum Msg { .. }                          // what can happen
pub enum Job { .. }                          // work off the UI thread
pub fn run(move job: Job, d: desk.Desk, say: (move Msg) -> ()) needs { kube.Online }
pub fn on(mut s: State, move m: Msg, c: front.Ctx, mut out: front.Out<Msg, Job>)
pub fn draw(s: State, c: front.Ctx, mut v: ui.View<Msg>)     // in its place
pub fn over(s: State, c: front.Ctx, mut v: ui.View<Msg>)     // its dialogs and menus, drawn at the root over everything
```

- `on` and `draw` never wait: no network, no files. Ask with `out.run(job)`, or `out.stream("name", job)` for something that
  goes on. Starting a stream ends the old one of that name and its late messages are dropped; `out.stop("name")` ends it.
  Ending a stream cancels its thread: network waits stop at once, so clean up with `defer`.
- `run` runs on its own thread and may `say` as often as it likes. A Tauri command is a job that says one `Msg`; a Tauri channel or
  event is a job that says many. `std.sys.Env` is there as a snapshot.
- Ask the window for the rest with `out.want(..)`: open an object, change view, copy, notice, open a page. `out.after(ms, msg)` is
  `setTimeout`, `out.focus` moves the keyboard focus. If a `Want` is missing, add it at the end of the enum in `front` and handle it in `win`.
- Pure logic (the `lib/*.ts` files) goes in its own file with its `*.test.ts` cases ported as tables.
- Nothing knows what the pointer is over except the renderer: use `hover_bg`, `hover_color`, `hover_border` and `v.is_hovered(id)`.

## Blood's UI, what we learned

- **Colours blend in linear light**, browsers in sRGB: a translucent colour looks much stronger. `rgba()` and `color-mix(.., transparent)` of
  the original become an opaque `look.mix(color, share, background)`. `opacity` on a group is fine for disabled things.
- `ui.Box` is `w: .Fill, h: .Hug` by default, `ui.Style` has the paint. `v.style(..)` ids last one frame. Style has no margin: use `gap`,
  `pad`, spacers.
- Text wraps in a box narrower than it: cut it with `look.cut(mut v, s, w, font)`, and give the box the width.
- Long lists: `look.rows` with a `look.Roll` in the state. Rows of unequal height: `ui.VList`.
- `v.scroll` scrolls by itself. `v.on_click` first inside a container makes all of it clickable. A menu needs the spot it opens at:
  `look.at_press`.
- Overlays are drawn where they are declared, so dialogs and menus go in `over`, never deep in `draw`.
- A closure that captures cannot be stored in a variable; pass it straight into the call. `v.scope(key, wrap) { mut v => .. }` turns
  the messages of a part into yours; `out.adopt(move part, ..)` does it for what it asked.
- Fonts: `look.REGULAR/MEDIUM/SEMIBOLD/BOLD` (system) and `look.MONO*` (IBM Plex Mono). `tabular_digits: true` for numbers that change.
- More: `~/.blood/bin/blood guide ui`, `blood-src/pkg/ui/README.md`, and `apps/bterm` there as a big example (terminal panes, editor).

## Look at it

`target/win --kubeconfig .100x/kind.kubeconfig --play script.txt` runs the real app with no window on screen and does what the script says
(steps at the top of `win/play.blood`: `quiet`, `click X Y`, `tap root/sheet/head`, `key cmd+k`, `text`, `wheel`, `shot out.png`). Always with
a scratch `HOME`. Compare the shots with `docs/user/src/img/*.png` of the original and, for views without a picture there, with the
Svelte file's markup and CSS. **Open every shot and look at it**, dark and light, empty and error states too.

## Done

1. Every component, store and command of your list is ported with its behaviour, texts, keys and tests; what is not, is in your report with
   the reason. No stubs, no `TODO`.
2. `scripts/blood check PKG`, `scripts/blood test PKG` clean, and a script in `play/<area>.txt` that walks through the area.
3. You looked at the shots in both themes.
4. Committed with only your own folders, plus the lines you added in `front`/`win`.
