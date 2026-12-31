# Working on nauvi in Blood

For people and coding agents. `CLAUDE.md` points here. What the program is: [README.md](README.md). Installing it as a user:
[docs/install.md](docs/install.md). The packages, the shared pieces and what is surprising in Blood: [PORTING.md](PORTING.md), and for the app
[DESKTOP.md](DESKTOP.md). What differs from the original: [PARITY.md](PARITY.md).

## From nothing to a running program

| | macOS (Apple silicon) | Linux (x86-64, ARM) | Windows (x86-64) |
|---|---|---|---|
| Get what it needs | Command Line Tools for Xcode 26, and [Blood 0.0.26](#what-it-needs) | `scripts/setup-linux.sh` | `scripts\setup-windows.ps1 -SystemOnly` (as administrator), then `scripts\setup-windows.ps1` |
| Check | `scripts/blood check` | the same | `scripts\blood.ps1 check` |
| Test | `scripts/blood test` | the same | `scripts\blood.ps1 test` |
| Build the command line | `scripts/blood build cli --release -o target/nauvi` | the same | `scripts\blood.ps1 build cli --release -o target\nauvi.exe` |
| Build the app | `scripts/app.sh` | `scripts/blood build win --release -o target/nauvi-desktop` | `scripts\blood.ps1 build win --release -o target\nauvi-desktop.exe` |
| Build and install | `./install.sh --build` | the same | `powershell -ExecutionPolicy Bypass -File install.ps1 -Build` |
| A package for others | `scripts/package.sh` | the same, on Ubuntu 22.04 | `powershell -ExecutionPolicy Bypass -File scripts\package.ps1` |

A first check takes about a minute, a build of the app 15 s
to 3 minutes. Each needs up to 4 GB of memory: run one at a time on a machine with 16 GB.

**Always go through `scripts/blood` (`scripts\blood.ps1`)**, never a `blood` from the PATH: it checks the version, keeps Blood from switching to
another one, and picks the macOS SDK or the Clang.

## What it needs

- **Blood 0.0.26**, exactly. `scripts/blood` looks in `~/.blood/bin`, `scripts\blood.ps1` in `%LOCALAPPDATA%\Programs\Blood\bin`; `BLOOD=PATH` names another.
  To get it on macOS or Linux:
  `curl -fsSL https://raw.githubusercontent.com/anomalyco/blood/v0.0.26/tools/install/install.sh | sh -s -- --version 0.0.26`
- **macOS**: an SDK of macOS 15 or 26. Blood's linker cannot read the 27 one; `scripts/blood` picks an older one when it is there.
- **Linux**: Clang and lld 19 or newer (`BLOOD_CC` names the Clang; `clang-19` is found by itself), the headers of Wayland, xkbcommon, XCB
  with RandR, FreeType, HarfBuzz, Fontconfig and D-Bus, `pkg-config`, and wgpu-native v29.0.1.1: its headers in `/usr/local/include/webgpu`
  and **only** `libwgpu_native.a` in `/usr/local/lib`. With the `.so` beside it, the program would need that file wherever it runs.
  `scripts/setup-linux.sh` does all of it on Debian and Ubuntu; elsewhere install the same by hand.
  To run the app: a Vulkan driver (`mesa-vulkan-drivers` draws without a graphics card) and glibc as new as where it was built.
- **Windows**: Visual Studio Build Tools with the C++ workload and a Windows SDK, and LLVM 19 or newer (`clang.exe`, `lld-link.exe`).
  Run `powershell -ExecutionPolicy Bypass -File scripts\setup-windows.ps1 -SystemOnly` as administrator for those, then run
  `powershell -ExecutionPolicy Bypass -File scripts\setup-windows.ps1` as the normal user so Blood 0.0.26 installs under `%LOCALAPPDATA%`.
  A processor without AVX2 needs `$env:BLOOD_CPU = 'x86-64'`; `scripts\package.ps1` always sets it. Both binaries link `libvcruntime` statically
  and need no separate Visual C++ redistributable (only Windows 10/11 system DLLs and UCRT).
- Nothing else: no Node, no Rust, no Python for the program itself. `scripts/*.py` need Python 3, the comparisons docker and kubectl.

## Rules

- **Never use the developer's own cluster.** Every run of a binary gets `--kubeconfig FILE` of a test cluster, and the app also
  `--config-dir SCRATCH`. `scripts/setup.sh` makes one with kind (`target/kind.kubeconfig`); any k3s or kind works.
- The bar is the original: same commands, same words, same keys. A bug of the original is fixed here and written in [BUGS.md](BUGS.md).
- `PARITY.md` is written by `scripts/parity_table.py`; edit `scripts/parity-notes.md` and `scripts/parity.table`, not the result.
- Tests stand beside the code (`tests.blood`, `*_tests.blood`). Code with a branch in it leaves a test behind.

## What is different on each system

Code asks `std.os.macos()` or `std.os.target()`; there are no files per system except `mac/` and `host/`. When you touch one of these, look at all three:

- **Paths** (`kube/host_path.blood`): inside the program they have `/`, on Windows too. `host_path` turns `\` around at the door (arguments, the
  environment, kubeconfigs). Use `home()`, `is_abs()`, and `exe_name()` for a program that is started.
- **Shortcuts** (`front/keys.blood`): Blood calls Ctrl `cmd` on Linux and Windows, and the Windows key `ctrl`. Write `front.MAIN` for "Cmd or
  Ctrl" and read `front.held(mods)`; never look at `mods.ctrl` yourself. A terminal keeps the keys a shell needs (`to_shell`).
- **Fonts**: the system's on macOS, Segoe UI on Windows, Inter from `fonts/linux` on Linux (`win/linux_fonts.blood` tells Fontconfig).
- **Zoom** (`win/run.blood`, `outside`): off the Mac, Blood makes the window itself larger; it is given its size back. On Windows, Blood does not tell the app
  about a size the app itself sets, so `outside` also passes it to the scene.
- **One running app** (`desk/instance.blood`): a Unix socket, on Windows a port of 127.0.0.1 with a token in a private file (`desk/instance_port.blood`).
- **Tests on Windows**: five end at once there, for what only a Unix has (`sh`, owner and group, the login shell). Tests that need a program of their own
  make a small `.exe` with the `csc.exe` of Windows' .NET Framework.
- **Folders**: settings are in `~/Library/Application Support/com.nauvi.blood`, `~/.config/com.nauvi.blood` or `%APPDATA%\com.nauvi.blood`.

## Test the app

`--play` drives the app from a script without showing a window, and writes pictures:

```sh
target/nauvi-desktop --kubeconfig KIND --config-dir SCRATCH --play play/sheet.txt
```

It ends with 0 when every step found what it looked for. `play/*.yaml` are the objects some of the scripts need; `play/panel*.txt` and
`play/code.txt` also need the `nauvi://` link that their first line shows, as the last argument. **Look at the pictures.**
Linux without a screen: `Xvfb :77 & DISPLAY=:77 ...`, and `xdotool` presses real keys, which a played script does not test.
A played script never touches the clipboard.

## Before a commit

```sh
scripts/blood check && scripts/blood test
scripts/blood build win --emit ir --target x86_64-pc-windows-msvc -o /tmp/ir && rm -rf /tmp/ir     # does it still compile for Windows? works from any system
```

A change to what a system does was not tested until it ran there. Say in the commit where it did.

## A release

1. The version is in `desk/instance.blood`, and in five more files that `scripts/package.sh` names and compares. `ORIGINAL` beside it is the
   nauvi in Rust that this is a port of: it changes only when the port follows a newer one.
2. Build a package on each system: `scripts/package.sh` on a Mac and on Ubuntu 22.04 (for an older glibc) on both processors, `scripts\package.ps1` on Windows.
3. Put the packages and one `SHA256SUMS` with a line for each into one release named `v` and the version. `install.sh` and `install.ps1` take the newest
   and refuse a file that `SHA256SUMS` does not name.
