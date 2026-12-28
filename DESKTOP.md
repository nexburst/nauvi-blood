# Porting the desktop app

Source: `desktop/src` (Tauri backend) and `desktop/ui-src/src` (Svelte UI) of nauvi v0.5.0. Here: one native program in Blood, no
web view. The bar is **1 to 1**: every view, dialog, menu, shortcut, text, colour, size and rule of the original, at 1280x800 in both
themes. Read `PORTING.md` first (commands, run rules, Blood gotchas, bugs of the original); all of it holds here too.

## Packages

| Package | What |
|---|---|
| `look` | theme tokens, icons, controls, tips, menus, dialogs, long lists. `gallery` shows them |
| `front` | the contract: `Ctx` (what a part reads), `Event`, `Out` and `Want` (what it asks), the keymap, names and icons of views, error texts |
| `desk` | the backend: `Desk`, shared by all threads: settings, contexts, sessions, approvals, proxies, memory |
| `bits` | small pieces several parts show: state glyphs, empty and out-of-reach states, code spans, container squares, sparklines, usage charts. One file per piece |
| `code` | the YAML and text editor: highlighting, search, folding, side by side of changes |
| `rail` | header, hotbar, berths, sidebar with the cluster tree, footer |
| `sheet` | the table of a kind, its toolbar, row menu |
| `act` | the dialogs of actions (delete, scale, drain, create...) and their side panels |
| `panel` | the detail panel of an object |
| `dock` | logs and terminals |
| `fwd` | port-forwards |
| `home` | overview, workloads, applications, welcome |
| `packs` | Helm releases and charts |
| `fleet` | cluster catalog and cluster settings |
| `vulns` | image security, registry tags |
| `prefs` | settings, command palette, help, notifications, Ask AI, updates, diagnostics |
| `win` | the windows: loop, threads, navigation, history, protected clusters, layout, tips, where they stand (`place.blood`) |
| `mac` | what macOS says and Blood's windows keep to themselves: links, the icon in the Dock, Quit |

Which slots a part has and in what order they lie over each other: `win/frame.blood`. `win/parts.blood` is generated (`scripts/wire.py`).

## A part

```blood
pub struct State { .. }                      // what it remembers; every field has a default
pub enum Msg { .. }                          // what can happen; must be clonable (no connections or handles in it)
pub enum Job { .. }                          // work off the UI thread
pub fn run(move job: Job, d: desk.Desk, at: front.At, say: (move Msg) -> ()) needs { kube.Online, std.tasks.Tasks }
pub fn on(mut s: State, move m: Msg, c: front.Ctx, mut out: front.Out<Msg, Job>)
pub fn tell(mut s: State, e: front.Event, c: front.Ctx, mut out: front.Out<Msg, Job>)              // something changed around it
pub fn key(mut s: State, k: front.Command, ix: u64, c: front.Ctx, mut out: ..) -> bool             // a shortcut; true: taken
pub fn draw / banner / side / over / toolbar ... (s: State, c: front.Ctx, mut v: ui.View<Msg>)     // its slots
```

- `on`, `tell`, `key` and the slots never wait: no network, no files. Ask with `out.run(job)`, or `out.stream("name", job)` for
  something that goes on. Starting a stream ends the old one of that name and its late messages are dropped; `out.stop("name")` ends it.
- `run` runs on its own thread and may `say` as often as it likes. A Tauri command is a job that says one `Msg`; a Tauri channel or
  event is a job that says many. Get a connection with `d.client(at.place)?` (a request) or `d.watching(at.place)?` (a stream), and
  `close()` it in a `defer`. A cancelled job sees its network waits end at once; wait with `std.tasks.sleep` (never `std.time.sleep`)
  and stop when it fails.
- **A job works on the cluster shown when it was asked for.** When the window shows another one, the window ends all of them and sends
  `Event.Cluster`: forget everything about the old one. What goes on in the background (a port-forward, a terminal, a drain) is
  `out.keep(Started { job, stream, cluster: .Some(id) })`.
- **Everything that changes the cluster** goes through `out.change("Delete pod demo/web", job, refused)`, so a protected cluster asks for its
  name first, and the job itself calls `d.allow(at.place, .Change, at.confirm)?` before the first request (see `desk.Gate` for the others).
- Ask the window for the rest with `out.want(..)`: open an object, change view, copy, notice, open a page. `out.after(ms, msg)` is
  `setTimeout`, `out.focus` moves the keyboard focus. If a `Want`, an `Event` or a field of `Ctx` is missing, add it at the end of its list
  in `front`, handle it in `win`, and commit that alone, at once.
- What must outlive the app: a setting (`Want.Settings`), or `Want.Remember` under a key of your own (`"sheet.columns"`), read from `c.memory`.
- `c.now_ms` for ages; it moves once a second, and so does `Event.Tick`.
- Pure logic (the `lib/*.ts` files) goes in its own file with its `*.test.ts` cases ported as tables.
- Nothing knows what the pointer is over except the renderer: use `hover_bg`, `hover_color`, `hover_border` and `v.is_hovered(id)`. A `title`
  of the original is `look.tip(mut v, text)` right after the control.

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
- `on_input` belongs to the node that was closed last: write it after the container's `}`, never first inside it (it does nothing
  there, and nothing tells you). `on_click`, `on_drag` and `look.tip` may come first inside.
- Only the topmost node with an `on_input` gets the wheel: a row that has one sends `.Wheel` on. `dy` is positive downwards.
- A canvas draws at most 256 strokes and says nothing about the rest: a dashed line is one stroke with `dash_period`, `dash_duty`
  and `caps: ui.CAP_DASH` (without the cap bit it is solid), not one stroke per dash.
- "This changed" is `look.stir(v, name, n, secs)`: 1 when `n` changes, falling to 0. It must be asked for in every draw; the first one
  gives 0.
- A release comes only to the node whose `on_input` answered the press with `.Take` or `.Send`.
- Only `look.tip` shows a tip; `describe_click_label` is for screen readers.

## Build while others write in the same folder

Several people write parts here at once. `scripts/mine rail -- check rail` builds the last commit plus **your own folders as they are now**
(`scripts/mine rail,front -- test rail`), so nobody's half-written code stops you. The app:

    scripts/mine rail -- build win --release -o "$PWD/target/bin/rail"

Commit often, only your own paths: `git add rail && git commit -m ... -- rail`. If git says the index is locked, try again. Never
`git add -A`, never stash, never change another part's folder: tell its owner in your report.

## Look at it

`target/bin/rail --kubeconfig .100x/kind.kubeconfig --config-dir DIR --play script.txt` runs the real app with no window on screen and does
what the script says (steps at the top of `win/play.blood`: `quiet`, `click X Y`, `tap root/page/main/...`, `key cmd+k`, `text`, `wheel`,
`shot out.png`). Always with a scratch `HOME` and a scratch `--config-dir` (its `settings.json` sets theme, view, `"welcomed": true`).

**The original to compare with** runs too: `scripts/ref.mjs` takes pictures of the Svelte app on its fake backend in a headless Chrome,
drives it with Playwright, and prints the rectangles, fonts, colours and paddings of any selector (`REF_UI` is in your brief):

    node scripts/ref.mjs out.png --light --view Pods --steps steps.mjs --boxes '[data-testid=row-menu] *'

Its fake cluster has other objects than kind; compare layout, sizes, colours and words. Put pictures side by side with `ffmpeg ... hstack`.
**Open every picture and look at it**, dark and light, empty and error states too. Small differences of the text renderer are fine;
different sizes, positions over 1 px, colours, words or missing states are not.

## Done

1. Every component, store, lib file and command of your list is ported with its behaviour, texts, keys and tests; what is not, is in your
   report with the reason. No stubs, no `TODO`.
2. `check` and `test` of your packages are clean, and a script in `play/<area>.txt` walks through the area.
3. You looked at your pictures next to the original's in both themes, and fixed what differed.
4. Bugs of the original are fixed and written down in `BUGS.md`.
5. Committed with only your own folders, plus the lines you added in `front`/`win`.

## Dragged edges, Ask AI, links

- What is dragged sideways gets `look.tip(mut v, look.WIDTH_GRIP)` instead of a tip (`HEIGHT_GRIP` for up and down): the pointer
  changes, nothing pops up. The edge of the detail panel is done by the window.
- An Ask AI terminal started while `settings.ask_ai_open_views` is on: `d.grant_show(at.place)` gives a token for its environment
  (`contexts.SHOW_SESSION_ENV`, and `contexts.SHOW_APP_ENV` with this program's path); `d.revoke_show(token)` when its process ends.
  The window does the rest. `front.Event.AskAiSaid { token, line }`: write `\r\n\x1b[90m$line\x1b[0m\r\n` in the terminal with that token.
- `front/ai.blood`: objects collected for Ask AI. Offer it only while `c.ai_offered()`; `prefs` says with `Want.AiFound` whether a
  program was found, shows `c.ai_list()` under the header's button, and reads `c.ai_about` in `ask_ai` (not empty: about those).
- `c.ai_shown` is the object `nauvi show` opened, while the panel shows it: the panel then says "Opened by Ask AI".
- Never start the app without `--play` in a test: it opens a window on the user's screen. `--hand-over` with a link only talks to an
  app that runs with the same `--config-dir`.
- To scroll to a part of a view, or to know which one is in sight, ask with `Want.Watch { part, ids }`: `Ctx.rect(id)` then says where
  those nodes lie and `Event.Laid` comes when it changes. Draw the content in a `v.list` with one child and `ListAt.top` as the offset.
- The command palette asks the table on screen with `Event.AskRows`: `sheet` answers with `Want.Rows` (what is selected or focused, and
  every row shown). `dock` says with `Want.DockOpen` whether it shows its tabs. `Want.Press` does what a shortcut does.
- `AiObject.issue` is a reason (a word, a state), `how` where it comes from: `prefs` writes the prompt's words around it.
