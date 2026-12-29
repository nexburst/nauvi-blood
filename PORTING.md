# Porting nauvi to Blood

Source: nauvi v0.5.0 (Rust). Here: the same program in Blood 0.0.26. The bar is **1 to 1**: same
commands, same output byte for byte (times aside), same exit codes, same error texts, same rules
and edge cases. Doc comments in the Rust code explain why something is done: keep the behaviour,
shorten the comment.

## Commands

- `scripts/blood check PKG`, `scripts/blood test PKG`, `scripts/blood build nauvi.main --release -o target/nauvi`
  (always this wrapper: it sets the SDK the linker needs). Check one package at a time, it takes about a second.
- `scripts/blood map 'std.text.*' --docs` and `scripts/blood show NAME` look things up. All signatures:
  `~/.blood/default/share/skill/{std.sig,pkg.sig}` (grep them); guides: `~/.blood/bin/blood guide language|effects|
  concurrency|std|bytes|testing|packages|perf|ui`; traps: `~/.blood/default/share/skill/references/traps.md`.
- The test cluster is kind, kubeconfig `.100x/kind.kubeconfig` (context `kind-nauvi-blood`). **Never** read or use
  `~/.kube/config` and never run a binary without an explicit kubeconfig: it points at a production cluster.

## Packages (one folder, one namespace each)

| Package | What | From the original |
|---|---|---|
| `vendor/tls` | TLS 1.3, with client certificates added | upstream pkg/tls |
| `base` | text, ages, sizes, the JSON tree | age, text, human, bounded_list |
| `kube` | kubeconfig, login, connection, HTTP, WebSocket, watch lines, errors | client, auth, errors, exec_credentials, proxy*, connect_timeout, forward_client, liveness, poll, reconnect |
| `res` | resources | resources/*, get, describe, pods, access, action_access, actions, owner, watch |
| `logs` | logs | logs, workload_logs |
| `shell` | exec, attach, debug, node shell, terminal, port-forward, shell kubeconfig | exec, attach, debug, node_shell, terminal, portforward/*, shell_kubeconfig, context_mode |
| `helm` `images` `tags` | helm/*, image_security/*, registry_tags/* | |
| `insight` | metrics, prometheus*, overview/*, problems, applications, usage*, workload_usage | |
| `contexts` | catalog/*, kubeconfig_edit/*, kubectl_download, links, show_request, ask_ai* | |
| `mcpd` | mcp/* | |
| `cli` (namespace `nauvi`) | args, main, cli, cli_links | |

Add a dependency only downwards in this list. If you need something from a package another helper owns, do not edit it:
write what you need privately, or say so in your report.

## Shared pieces, use them

- `base.Json`: parsed JSON, nodes are `u32`, missing is `base.NONE` and safe everywhere:
  `j.text(pod, ["metadata", "name"])`, `j.at`, `j.get`, `j.items(list)`, `j.key(value)`, `j.find(list, "type", "Ready")`,
  `j.int_or`, `j.flag`, `j.has`. Read-only code takes `(j: base.Json, n: u32)`. Objects that are changed are
  `std.json.Value` (`j.value(n)`, `base.Json.of(v)`).
- `base.age_of(rfc3339)`, `base.single_line/one_line/shorten/pad/join/chars_len`. Rust's `{:<20}` is `base.pad(s, 20)`.
- `kube.Error` is the error type of everything that talks to a cluster or fails with a message: `fail kube.said("..")` is
  `anyhow!`/`bail!`; `e.message()` is the original's `error_text`; `e.code()` the HTTP status.
- `kube.Client` (`get(path)`, `ask_json(Request)`, `ask`, `start` for streams) and `needs { kube.Online }` for all host
  access a request needs. `kube.quote(s)` for path and query parts.
- Values serialised to JSON for the user or the app keep the original's serde names (`@derive(std.Json)`, `@json(rename: ..)`).

## Blood in ten lines

- No `impl T {}` for methods: `pub fn T.name(t: T, ..)`; `impl std.Show for T { fn show(x: Self, mut s: str) { .. } }`.
- Order is `-> T needs { .. } fails { .. }`. `match move (try f()) { .Ok(x) => .., .Err(e) => fail e.clone() }`.
  `try { a()? } catch { e => .. }`; `a() ?? fallback`. `text.find(x)` **fails** `NotFound`: `s.find(":") ?? s.len()`.
- `namespace`, `region`, `test`, `type`, `view`, `linear` are keywords: call a namespace field `ns`.
- Values kept must be owned: write `.clone()` (a `view T` uses `.to_owned()`). `s[a..b]` is a `str`, but inside an `if`
  expression it is a view. In a `for x in xs` loop, `x` is borrowed.
- `linear` values (`Fd`, `tls.io.Stream`, `kube.Conn` holds them) must be closed on **every** path, `fail` included.
- One flat name space per package: prefix private helpers with their topic (`mask_find_keys`, not `find`).
- Numbers: no `as`; `.to_u64()`, `.to_i64()`. Overflow, bad indexes and slicing inside a UTF-8 character **trap**: guard them.
- A char from `s.chars()` is a `u32`-like number. `s.byte(i)`, `s.len()` count bytes. `"$name ${a.b}"` interpolates; `$$` is a dollar.
- Services: `needs { kube.Online, std.sys.Stdio }`. Tests use `provide { std.sys.Clock.Fixed } { .. }`.
- `for`/`while`/`loop (a: T = x) { continue(..) / break v }`. `Vec` literals `[a, b]`, sort: `v.sort_by({ (a: T, b: T) -> std.Ordering => .. })`.
- **Join a task only when `is_finished()`** while others of its scope go on. On Linux a join that starts as its task ends can wait for ever (Blood
  0.0.25 and 0.0.26; seen in 1 of 10 runs on a busy machine): the task writes that it is done, and nobody wakes the one that waits. At the end
  of a scope, when all end, joining is safe. `shell.ForwardServer.run` and `win.run_app` show how.

## Definition of done for a module

1. It has every behaviour of the original module. Nothing is stubbed, no `TODO`; what truly cannot be done in Blood is listed in
   your report with the reason.
2. The original's unit tests are ported (tables as tables) in `PKG/<module>_tests.blood` and pass.
3. `scripts/blood check PKG` and `scripts/blood test PKG` are clean.
4. Compared with the Rust binary on the kind cluster where the CLI shows it:
   `RUST=target/rust/nauvi` (official v0.5.0 build).
5. Committed: `git add PKG && git commit` with only your own folders (others work in the same tree; never `git add -A`, never stash,
   never reset). End messages with `Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>`. Never push.

## Rules every program run follows

- Give every run an explicit `--kubeconfig .100x/kind.kubeconfig` **and** a scratch `HOME` (`HOME=$(mktemp -d)`), so nothing can fall back to
  `~/.kube/config`. This happened once with a throwaway program that ignored its flag (`std.os.args()` has no program name).
- `needs { kube.Online }` inside `fork`: wrap the scope in `provide { std.sys.Env.Snapshot } { .. }`. `main` provides `std.sys.Host` and
  `std.tasks.PoolTasks`.
- Slow commands: split independent parts (tests of several packages, builds) and run them at the same time in one call. No reduced coverage.

## Bugs of the original

The port is 1 to 1 except for bugs. When you find one in the Rust or Svelte code (wrong result, lost data, a leak, a crash, a silent
failure, a text that says something false), **fix it here and write it down in `BUGS.md`**, in the form at its top. Be sure it is a bug: name the lines in
the original and how it shows. A choice you would have made differently is not a bug. Where the fix changes the output of a command,
the parity script gets the case with the reason, so that it stays the only allowed difference there.
