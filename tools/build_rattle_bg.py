#!/usr/bin/env python3
"""Eigenständiges Hintergrund-Build-Skript für Rattle (./bootstrap.sh).

Läuft völlig unabhängig von Agenten- oder Terminal-Sitzungen (via setsid/nohup),
schreibt Logs, prüft Voraussetzungen und überwacht RAM/Swap/Festplatte.

Nutzung:
  python3 tools/build_rattle_bg.py --start      # startet detached im Hintergrund
  python3 tools/build_rattle_bg.py --status     # zeigt PID, Stage, RAM, Log-Ende
  python3 tools/build_rattle_bg.py --stop       # beendet laufenden Build sauber
  python3 tools/build_rattle_bg.py --run        # führt den Build im Vordergrund aus (z.B. in tmux)
"""
from __future__ import annotations

import argparse
import hashlib
import os
import shutil
import signal
import subprocess
import sys
import threading
import time
from pathlib import Path

EXPECTED_COMMIT = "3237c1496bb7566637d2bacf51c67d8c984d4e56"
DEFAULT_RATTLE_ROOT = Path("/home/freddy/Projekte/rattle")
STATE_DIR = Path("/home/freddy/Projekte/tern/build/rattle_bg")
PID_FILE = STATE_DIR / "build.pid"
LOG_FILE = STATE_DIR / "build.log"
STATUS_FILE = STATE_DIR / "status.txt"


def now_iso() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S")


def read_meminfo() -> dict[str, int]:
    info: dict[str, int] = {}
    try:
        for line in Path("/proc/meminfo").read_text().splitlines():
            parts = line.split()
            if len(parts) >= 2 and parts[1].isdigit():
                info[parts[0].rstrip(":")] = int(parts[1])  # KiB
    except OSError:
        pass
    return info


def mem_summary() -> str:
    m = read_meminfo()
    if not m:
        return "RAM: unbekannt"
    mem_total = m.get("MemTotal", 0) / (1024 * 1024)
    mem_avail = m.get("MemAvailable", 0) / (1024 * 1024)
    swap_total = m.get("SwapTotal", 0) / (1024 * 1024)
    swap_free = m.get("SwapFree", 0) / (1024 * 1024)
    return (
        f"RAM frei: {mem_avail:.1f}/{mem_total:.1f} GiB | "
        f"Swap frei: {swap_free:.1f}/{swap_total:.1f} GiB"
    )


def disk_summary(path: Path) -> str:
    try:
        usage = shutil.disk_usage(path)
        return f"Disk frei ({path}): {usage.free / (1024**3):.1f} GiB"
    except OSError:
        return "Disk: unbekannt"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def is_pid_alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


def get_running_pid() -> int | None:
    if not PID_FILE.exists():
        return None
    try:
        pid = int(PID_FILE.read_text().strip())
    except ValueError:
        return None
    return pid if is_pid_alive(pid) else None


def check_prereqs(rattle_root: Path) -> None:
    rattle_dir = rattle_root / "rattle"
    bootstrap = rattle_dir / "bootstrap.sh"
    if not bootstrap.is_file():
        raise RuntimeError(f"bootstrap.sh nicht gefunden: {bootstrap}")

    for tool in ("bash", "git", "cargo", "rustup", "gcc", "diff", "sha256sum"):
        if shutil.which(tool) is None:
            raise RuntimeError(f"Fehlendes Systemprogramm: {tool}")

    head = subprocess.check_output(
        ["git", "-C", str(rattle_root), "rev-parse", "HEAD"], text=True
    ).strip()
    if head != EXPECTED_COMMIT:
        raise RuntimeError(
            f"Falscher Commit in {rattle_root}: erwartet {EXPECTED_COMMIT}, gefunden {head}"
        )

    targets = subprocess.check_output(
        ["rustup", "target", "list", "--installed"],
        cwd=str(rattle_root / "antt"),
        text=True,
    )
    if "x86_64-unknown-linux-musl" not in targets.split():
        raise RuntimeError(
            "Rust-Target x86_64-unknown-linux-musl fehlt in antt. "
            "Bitte: (cd ../rattle/antt && rustup target add x86_64-unknown-linux-musl)"
        )

    free_gb = shutil.disk_usage(rattle_dir).free / (1024**3)
    if free_gb < 15:
        raise RuntimeError(f"Zu wenig freier Speicherplatz: {free_gb:.1f} GiB (< 15 GiB)")


def write_status(text: str) -> None:
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    STATUS_FILE.write_text(f"[{now_iso()}] {text}\n")


def run_build(rattle_root: Path, incremental: bool) -> int:
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    PID_FILE.write_text(f"{os.getpid()}\n")

    rattle_dir = rattle_root / "rattle"
    start_ts = time.time()

    def log(msg: str) -> None:
        print(f"[{now_iso()}] {msg}", flush=True)

    try:
        log("Starte Rattle-Background-Build")
        log(mem_summary())
        log(disk_summary(rattle_dir))
        check_prereqs(rattle_root)
        log(f"Voraussetzungen ok (Commit {EXPECTED_COMMIT[:9]})")

        cmd = ["nice", "-n", "10", "bash", "./bootstrap.sh"]
        if incremental and (rattle_dir / "build" / "rattle").is_file():
            cmd.append("build/rattle")
            log("Inkrementeller Modus mit bestehendem build/rattle")

        write_status("RUNNING: ./bootstrap.sh gestartet")
        stop_event = threading.Event()

        def heartbeat() -> None:
            while not stop_event.wait(300):
                elapsed_min = (time.time() - start_ts) / 60.0
                msg = f"RUNNING ({elapsed_min:.0f} min) | {mem_summary()} | {disk_summary(rattle_dir)}"
                write_status(msg)
                log(f"[HEARTBEAT] {msg}")

        hb = threading.Thread(target=heartbeat, daemon=True)
        hb.start()

        env = os.environ.copy()
        env.pop("ANTT", None)
        env.pop("TIME", None)
        # Optional: JOBS kann per Umgebungsvariable übersteuert werden.
        # bootstrap/steps.sh drosselt automatisch auf JOBS=1, wenn MemAvailable < 4.3 GiB.

        proc = subprocess.Popen(
            cmd,
            cwd=str(rattle_dir),
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
            start_new_session=True,
        )

        def handle_signal(signum: int, _frame: object) -> None:
            log(f"Signal {signum} empfangen — beende Prozessgruppe {proc.pid}...")
            try:
                os.killpg(proc.pid, signal.SIGTERM)
            except ProcessLookupError:
                pass

        signal.signal(signal.SIGTERM, handle_signal)
        signal.signal(signal.SIGINT, handle_signal)

        assert proc.stdout is not None
        for line in proc.stdout:
            print(line, end="", flush=True)
            if line.startswith("Stage "):
                write_status(f"RUNNING: {line.strip()} | {mem_summary()}")

        rc = proc.wait()
        stop_event.set()
        elapsed_h = (time.time() - start_ts) / 3600.0

        if rc == 0:
            rattle_bin = rattle_dir / "build" / "rattle"
            if rattle_bin.is_file():
                digest = sha256_file(rattle_bin)
                msg = f"SUCCESS nach {elapsed_h:.2f} h | build/rattle sha256={digest}"
                log(msg)
                write_status(msg)
            else:
                msg = f"ERROR: bootstrap.sh Exit 0, aber {rattle_bin} fehlt"
                log(msg)
                write_status(msg)
                return 1
        else:
            msg = f"FAILED (Exit {rc}) nach {elapsed_h:.2f} h | {mem_summary()}"
            log(msg)
            write_status(msg)
        return rc
    except Exception as exc:
        msg = f"FAILED: {exc}"
        log(msg)
        write_status(msg)
        return 1
    finally:
        if PID_FILE.exists():
            try:
                if PID_FILE.read_text().strip() == str(os.getpid()):
                    PID_FILE.unlink()
            except OSError:
                pass


def cmd_start(rattle_root: Path, incremental: bool) -> int:
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    running = get_running_pid()
    if running is not None:
        print(f"Es läuft bereits ein Build (PID {running}). Nutze --status oder --stop.")
        return 1

    log_fh = LOG_FILE.open("ab")
    cmd = [sys.executable, str(Path(__file__).resolve()), "--run", "--rattle-root", str(rattle_root)]
    if incremental:
        cmd.append("--incremental")

    proc = subprocess.Popen(
        cmd,
        stdin=subprocess.DEVNULL,
        stdout=log_fh,
        stderr=subprocess.STDOUT,
        start_new_session=True,
        close_fds=True,
    )
    log_fh.close()
    time.sleep(0.5)
    print(f"Hintergrund-Build gestartet (PID {proc.pid}).")
    print(f"Log:    {LOG_FILE}")
    print(f"Status: python3 {Path(__file__).relative_to(Path.cwd()) if Path.cwd() in Path(__file__).parents else Path(__file__)} --status")
    print(f"Stop:   python3 {Path(__file__).relative_to(Path.cwd()) if Path.cwd() in Path(__file__).parents else Path(__file__)} --stop")
    return 0


def cmd_status(rattle_root: Path) -> int:
    running = get_running_pid()
    print(f"Prozess: {'LAUFEND (PID ' + str(running) + ')' if running else 'NICHT AKTIV'}")
    print(mem_summary())
    print(disk_summary(rattle_root / "rattle"))
    rattle_bin = rattle_root / "rattle" / "build" / "rattle"
    print(f"build/rattle: {'VORHANDEN' if rattle_bin.is_file() else 'FEHLT'} ({rattle_bin})")
    if STATUS_FILE.exists():
        print(f"Letzter Status: {STATUS_FILE.read_text().strip()}")
    if LOG_FILE.exists():
        lines = LOG_FILE.read_text(errors="replace").splitlines()
        tail = lines[-20:]
        print(f"\n--- Letzte {len(tail)} Zeilen aus {LOG_FILE} ---")
        for line in tail:
            print(line)
    else:
        print(f"Log noch nicht vorhanden: {LOG_FILE}")
    return 0


def cmd_stop() -> int:
    running = get_running_pid()
    if running is None:
        print("Kein laufender Build gefunden.")
        return 0
    try:
        os.killpg(running, signal.SIGTERM)
        print(f"SIGTERM an Prozessgruppe {running} gesendet.")
    except ProcessLookupError:
        os.kill(running, signal.SIGTERM)
        print(f"SIGTERM an PID {running} gesendet.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Rattle Background-Builder (detached)")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--start", action="store_true", help="Build detached im Hintergrund starten")
    group.add_argument("--status", action="store_true", help="Aktuellen Status und Log-Ende anzeigen")
    group.add_argument("--stop", action="store_true", help="Laufenden Hintergrund-Build beenden")
    group.add_argument("--run", action="store_true", help="Build im Vordergrund ausführen")
    parser.add_argument(
        "--rattle-root",
        type=Path,
        default=DEFAULT_RATTLE_ROOT,
        help=f"Pfad zum Rattle-Checkout (Standard: {DEFAULT_RATTLE_ROOT})",
    )
    parser.add_argument(
        "--incremental",
        action="store_true",
        help="Bestehendes build/rattle für Stage 1 nutzen (falls vorhanden)",
    )
    args = parser.parse_args()

    if args.start:
        return cmd_start(args.rattle_root.resolve(), args.incremental)
    if args.status:
        return cmd_status(args.rattle_root.resolve())
    if args.stop:
        return cmd_stop()
    return run_build(args.rattle_root.resolve(), args.incremental)


if __name__ == "__main__":
    raise SystemExit(main())
