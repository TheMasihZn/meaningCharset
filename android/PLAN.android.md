# PLAN: pyHost — one Android app that sets up Python on first run and runs the program

Same format as the rest of the plans. Owners: `done` · `masih` · `volunteer` · `masih+claude`. Size: S = an evening · M = a week · L = a month or more.

## What it has to do

One Android app that contains a Python environment, sets it up automatically on first run with whatever needs installing, and then opens the Python program inside the app.

## The three limits that decide the design

These are platform rules, not opinions. Everything below follows from them.

1. **No executing files from the app's own data directory.** Since Android 10, an app targeting API 29 or higher cannot `execve()` a file inside its home directory: it is a write-xor-execute violation enforced by SELinux, and `chmod +x` does not help. Files in the app's **native library directory** (`/data/app/.../lib/<abi>/`) carry a different SELinux label and *are* executable. This is why Termux stayed on target API 28 and left the Play Store.
   → **Every real executable ships inside the APK as `lib<name>.so` under `jniLibs/<abi>/`.** Nothing is downloaded and then run.
2. **No compiler on the device.** `pip` on Android can install a wheel but cannot build an sdist: there is no toolchain. A package with C or Rust in it needs a prebuilt Android wheel for `arm64-v8a`, or it does not install at all.
   → **Everything with native code is resolved at build time**, into the APK. Runtime `pip` is for pure-Python packages only.
3. **External storage is mounted `noexec`.** Nothing under `/storage/emulated/0` can be executed, whatever its permissions.
   → Work happens in app-private storage; shared folders are for handing files in and out.

So "a virtual environment that installs what it needs on first run" splits in two: the heavy half is decided when the APK is built, and the first run unpacks it and records what it did. That is the only version of this that works on a stock, unrooted phone.

## The libraries

| Piece | What it does | Note |
| --- | --- | --- |
| **Chaquopy** (Gradle plugin, `com.chaquo.python`) | CPython inside the app, calls both ways between Kotlin and Python, and a `pip` block resolved at build time | 17.0 covers Python 3.10–3.14, needs API 24+, AGP 7.3–9.2. The practical choice today. |
| **CPython's own Android support** (PEP 738, Tier 3 since 3.13) | Official `libpython*.so` plus the standard library in assets, built with the NDK | The long-term base; use it when something needs a build Chaquopy will not give. |
| **python-for-android / Buildozer / Kivy** | Builds a whole APK around Python, with Python owning the UI | Only if the interface is written in Python. Not this plan. |
| **BeeWare Briefcase + Toga** | Python-first packaging with native widgets; uses Chaquopy's wheel index underneath | An alternative to the Chaquopy route, not an addition. |
| **cibuildwheel** | Cross-builds Android wheels for packages that have none | How to get a missing native package, in a GitHub Action. |
| **`ProcessBuilder` + `applicationInfo.nativeLibraryDir`** | Runs the shipped `lib*.so` executables | The only supported way to run a binary. |
| **ffmpeg built as `libffmpeg.so`** (ffmpeg-kit style) | ffmpeg on the phone | The `.record` share step needs it. Check its licence against the project's licence rule. |
| **WorkManager + a foreground service** | First-run setup and anything long-running, without being killed | Setup must survive the screen going off. |
| **Jetpack Compose** | The app's own screens | Kotlin owns the UI; Python stays the engine. |

## Tasks

| ID | Task | Tags | Owner | Size |
| --- | --- | --- | --- | --- |
| P1 | New repo `pyHost`: empty Compose app, min API 24, `abiFilters = ["arm64-v8a"]` only, AGP and Chaquopy versions pinned | #android #setup | masih+claude | S |
| P2 | Chaquopy wired in, `pip { install("-r", "requirements.txt") }`, one Python module called from Kotlin, APK built by GitHub Actions and published to `latest` like screenCam | #android #python | masih+claude | S |
| P3 | First-run setup: extract the bundled environment into app-private storage, write `env.json` (Python version, packages and versions, abi, APK revision, when, how long it took), show progress on screen | #android #setup | masih+claude | M |
| P4 | Environment check on every launch: compare `env.json` with the APK; if the APK changed, set up again and keep the old environment beside it | #android #setup | volunteer | S |
| P5 | A writable site-packages directory on `sys.path`, with runtime `pip install` for pure-Python packages only, and a clear error naming the package when a wheel is missing | #android #python | masih+claude | M |
| P6 | Binaries as `lib*.so` in `jniLibs`, run through `ProcessBuilder` from `nativeLibraryDir`: a `run(name, args)` helper, logging, exit codes, a test binary | #android #exec | masih+claude | M |
| P7 | ffmpeg shipped that way, so the `.record` share step works on the phone | #android #record | volunteer | M |
| P8 | `meaningCharset` as a dependency: encode and decode on the phone, dictionary in app-private storage | #android #charset | masih+claude | M |
| P9 | Run the program: a screen that starts the entry point, streams stdout and stderr into the UI, and keeps it alive in a foreground service | #android #ui | masih+claude | M |
| P10 | The missing-wheel path: a GitHub Action that cross-builds Android wheels with `cibuildwheel` and publishes them as release assets, which the app's `pip` installs by URL | #android #wheels | volunteer | L |
| P11 | Size control: App Bundle or ABI splits, and a count of what each bundled package costs | #android #size | volunteer | S |
| P12 | Decide whether this ever goes on Play, which fixes the target API, or stays a sideloaded APK | #decision | **masih** | S |

## Known risks

| # | Risk | Where it is handled |
| --- | --- | --- |
| A1 | A wanted package has no Android wheel and cannot be built on the phone | P5 error path, P10 cross-build |
| A2 | The APK grows once the heavy packages are bundled | P11 |
| A3 | A binary to run is GPL, which conflicts with the licence rule | P7, and the licence policy in the main plan |
| A4 | Android kills the setup when the screen goes off | P3 foreground service |
| A5 | Google raises the required target API, breaking any exec-from-data-dir trick | P6 keeps everything in `jniLibs`, which stays legal; P12 |
