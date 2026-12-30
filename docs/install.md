# Install nauvi in Blood

It installs for your user only, beside an original nauvi and without touching it: every name ends in `-blood`. No password is asked.

> Not for production clusters: Blood is pre-alpha, and its TLS and cryptography are not audited.

| Your computer | What you need to run it |
|---|---|
| Mac with Apple silicon | macOS 15 or newer |
| Linux, x86-64 or ARM | glibc 2.35 or newer (Ubuntu 22.04, Debian 12, Fedora 36), and a Vulkan driver for the window |
| Windows, x86-64 | Windows 10 or 11 (64-bit); no separate Visual C++ runtime needed |

A Mac with an Intel processor cannot run it: Blood has no build for one.

## From a release

The repository is private, so first install [GitHub's `gh`](https://cli.github.com) and sign in with `gh auth login`. Then get the repository, or only
the one script, and run it:

```sh
gh repo clone Arturou/nauvi-blood && cd nauvi-blood
./install.sh                                                             # macOS and Linux
powershell -ExecutionPolicy Bypass -File install.ps1                     # Windows
```

It downloads the package for your computer, checks it against the release's `SHA256SUMS`, and installs it. Run it again to update.

## Built on your computer

```sh
scripts/setup-linux.sh                                                   # Linux, once: what the build needs (uses sudo)
./install.sh --build                                                     # macOS and Linux
```

On Windows, run `powershell -ExecutionPolicy Bypass -File scripts\setup-windows.ps1 -SystemOnly` as administrator (for Visual Studio Build Tools and LLVM),
then `powershell -ExecutionPolicy Bypass -File scripts\setup-windows.ps1` as the normal user (for Blood 0.0.26), and then:

```powershell
powershell -ExecutionPolicy Bypass -File install.ps1 -Build
```

On macOS you need the Command Line Tools for Xcode 26 and Blood 0.0.26: [AGENTS.md](../AGENTS.md#what-it-needs) has the command.

## Where it goes

| | The app | The command | Settings |
|---|---|---|---|
| macOS | `/Applications/nauvi-blood.app`, or `~/Applications` | `~/.local/bin/nauvi-blood` | `~/Library/Application Support/com.nauvi.blood` |
| Linux | "nauvi (Blood)" in the menu, and `nauvi-blood-desktop` | `~/.local/bin/nauvi-blood` | `~/.config/com.nauvi.blood` |
| Windows | "nauvi (Blood)" in the Start menu (`%LOCALAPPDATA%\Programs\nauvi-blood\nauvi-desktop.exe`) | `%LOCALAPPDATA%\Programs\nauvi-blood\bin\nauvi-blood.exe` | `%APPDATA%\com.nauvi.blood` |

The app also opens `nauvi://` links. With both programs installed, the system decides which one gets them.

## Options

| `install.sh` | `install.ps1` | |
|---|---|---|
| `--cli` | `-Cli` | only the command line |
| `--build` | `-Build` | build it here instead of downloading it |
| `--package FILE` | `-Package FILE` | a package you already have |
| `--uninstall` | `-Uninstall` | take it away; your settings stay |

`NAUVI_VERSION=v0.5.0` takes that release, `NAUVI_INSTALL_DIR` another folder.

## When something is wrong

- **Linux: the app does not open, or says something about a GPU.** Install a Vulkan driver. `sudo apt install mesa-vulkan-drivers` draws without a graphics card.
- **Linux: `GLIBC_2.35 not found`.** Your system is older than the package: use `./install.sh --build`.
- **`nauvi-blood: command not found`.** Put `~/.local/bin` on your PATH.
