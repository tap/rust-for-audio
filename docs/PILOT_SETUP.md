# Start the M2 pilot

Use this companion **before Entry A** in a fresh checkout. The original guide assumes x86-64 Linux. The owner [reported successful trials](audits/AUDIT_REGISTER.md#m2-human-trial-update) on macOS and Windows via Windows Subsystem for Linux (WSL). The specific setup commands here still need direct replay on those platforms. WSL runs Linux tools. Native Windows is outside this pilot. No audio device is needed.

## Choose one terminal

Prepare missing tools while online. Run commands one line at a time.

- **macOS** — In Terminal, run `xcode-select --install` if you need [Apple’s command line tools](https://developer.apple.com/xcode/resources/). Complete the dialog. The guide calls `g++`, which may use Apple Clang. For [Homebrew Python 3.12](https://formulae.brew.sh/formula/python@3.12), first [install Homebrew](https://brew.sh/) if needed. Follow its “Next steps” to add `brew` to your shell’s search path (`PATH`). Check `command -v brew`, then run `brew install python@3.12`.
- **Windows via WSL** — If needed, follow [Microsoft’s WSL installation steps](https://learn.microsoft.com/windows/wsl/install). For Ubuntu 24.04 run `wsl --install -d Ubuntu-24.04` in administrator PowerShell and restart if prompted. Open Ubuntu, finish account setup and keep the checkout under your Linux home directory (`~`). Use Ubuntu Bash and Linux installations of every tool for all remaining commands.
- **Linux or WSL** — In Ubuntu 24.04 Bash use `sudo apt update` then `sudo apt install build-essential python3`. On other distributions ensure `python3` selects Python 3.12 and install a C++17 compiler available as `g++`, standard headers and a linker.

## Check the tools

Install [rustup](https://rustup.rs/) in the chosen environment and follow its shell instructions. Rustup selects the compiler (`rustc`) and build tool (`cargo`). Open a fresh Bash shell (`bash`) in the checkout directory containing `pilot/` and `rust-toolchain.toml`.

On macOS with Homebrew, run `export PATH="$(brew --prefix python@3.12)/libexec/bin:$PATH"` in this final Bash session to select `python3`. Repeat this step if you restart Bash.

From the checkout root in Bash, prepare the pinned version once while online.

```bash
rustup toolchain install 1.88.0 --profile minimal --component rustfmt,clippy
```

Now run the [offline setup check](../tools/pilot-preflight.sh) from that same directory.

```bash
bash tools/pilot-preflight.sh
```

Expect Python 3.12, rustc and cargo 1.88.0, then **Setup passed**. The check builds and runs disposable Rust and C++ programs and removes them. It reads no answers and grades no tasks. If blocked, check `pwd` for the current directory and `command -v python3 rustup rustc cargo g++` for the selected programs. Correct the missing tool, version or directory and repeat. Temporary directories must allow execution.

If `CARGO_TARGET_DIR` is set, the check stops because its disposable build directory could hide a problem with Cargo’s output location during the trial. Run `unset CARGO_TARGET_DIR` in the trial shell and repeat the check there.

Open a private copy of the [blank trial sheet](../pilot/TRIAL.md). Continue with the [reader guide](../pilot/README.md) in this Bash session. The online install line in Entry A is already done. Resume at `rustc --version` and keep the same shell so it remembers `LAB`. Keep reviews, verification code and solutions closed until all attempts are recorded.

## Keep two private records per attempt

Keep both outside the checkout. Use an anonymous attempt code. Omit names, accounts, paths, device identifiers, raw logs and screenshots. Leave unknowns unknown. Never commit completed records.

1. **Setup** — Record checkout revision, platform (macOS, Windows via WSL plus distribution, or Linux), architecture, shell, tool versions, first failed command if any, setup help, fix and retry result. Record a stop before Entry A as a setup block with tasks unattempted.
2. **Learning** — Use the trial sheet for predictions, edits, explanations, observations and hints. Mark each attempted row independent pass, incorrect, assisted or blocked. Keep setup help distinct from task coaching. Revise preparation and retest any non-pass on a fresh copy, retaining the original result.

A successful preflight gives no learner credit. Every row requires independent completion before a pacing recommendation. [Owner acceptance](ROADMAP.md) remains separate.
