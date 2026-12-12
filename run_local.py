#!/usr/bin/env python3
"""
Pramaan Local Launcher — One command to run the complete Pramaan stack locally.

Usage:
  python run_local.py              # Interactive menu
  python run_local.py --all        # Start all services (backend + demo + frontend)
  python run_local.py --backend    # FastAPI backend only
  python run_local.py --demo       # Streamlit AI Research Assistant demo
  python run_local.py --frontend   # Next.js static preview (serve out/)
  python run_local.py --desktop    # Build & run Tauri desktop app
  python run_local.py --doctor     # Health check
  python run_local.py --setup      # First-time setup (fetch data, build frontend, build desktop)
"""
import argparse
import subprocess
import sys
import time
import signal
import os
from pathlib import Path
from threading import Thread

ROOT = Path(__file__).parent
PROCESSES = []


def run_cmd(cmd, cwd=None, background=False, env=None):
    """Run a command, optionally in background."""
    full_env = os.environ.copy()
    if env:
        full_env.update(env)

    if background:
        proc = subprocess.Popen(cmd, cwd=cwd or ROOT, env=full_env,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                text=True, bufsize=1)
        PROCESSES.append(proc)
        return proc
    else:
        return subprocess.run(cmd, cwd=cwd or ROOT, env=full_env, check=False)


def check_prereqs():
    """Check if basic prerequisites are met."""
    issues = []

    # Python packages
    for pkg in ["pandas", "numpy", "scipy", "fastapi", "streamlit", "yfinance"]:
        try:
            __import__(pkg)
        except ImportError:
            issues.append(f"Missing Python package: {pkg}")

    # Node.js
    try:
        subprocess.run(["node", "--version"], capture_output=True, check=True)
    except (subprocess.CalledProcessError, FileNotFoundError):
        issues.append("Node.js not found (needed for Next.js frontend)")

    # Rust/Cargo
    try:
        subprocess.run(["cargo", "--version"], capture_output=True, check=True)
    except (subprocess.CalledProcessError, FileNotFoundError):
        issues.append("Rust/Cargo not found (needed for Tauri desktop app)")

    # Data
    if not (ROOT / "data/raw").exists() or not list((ROOT / "data/raw").glob("*.csv")):
        issues.append("No raw data in data/raw/ (run --setup or 'pramaan fetch')")

    return issues


def setup_all():
    """First-time setup: fetch data, build frontend, build desktop."""
    print("🔧 Pramaan First-Time Setup")
    print("=" * 50)

    # 1. Install Python deps
    print("\n📦 Installing Python dependencies...")
    run_cmd([sys.executable, "-m", "pip", "install", "-e", ".[dev,api,dashboard,build]"])

    # 2. Fetch data
    print("\n📥 Fetching market data...")
    from src.cli import cmd_fetch
    import argparse
    cmd_fetch(argparse.Namespace(symbols=None, start="2019-01-01", end="2024-12-31", force=False))

    # 3. Build Next.js frontend
    print("\n🏗️  Building Next.js frontend (static export)...")
    frontend_dir = ROOT / "frontend"
    if not (frontend_dir / "node_modules").exists():
        print("  Installing npm dependencies...")
        run_cmd(["npm", "install"], cwd=frontend_dir)
    run_cmd(["npm", "run", "build"], cwd=frontend_dir)

    # 4. Build Tauri desktop app
    print("\n🦀 Building Tauri desktop app (debug)...")
    tauri_dir = ROOT / "frontend" / "src-tauri"
    run_cmd(["cargo", "build"], cwd=tauri_dir)

    print("\n✅ Setup complete! Run 'python run_local.py --doctor' to verify.")


def start_backend(host="127.0.0.1", port=8000):
    """Start FastAPI backend."""
    print(f"🌐 Starting FastAPI backend on http://{host}:{port}")
    run_cmd([
        sys.executable, "-m", "uvicorn", "src.api.main:app",
        "--host", host, "--port", str(port), "--reload"
    ], background=True)
    time.sleep(2)  # Give it time to start
    print(f"   Backend PID: {PROCESSES[-1].pid}")


def start_demo(host="localhost", port=8501):
    """Start Streamlit AI Research Assistant demo."""
    print(f"🔬 Starting AI Research Assistant demo on http://{host}:{port}")
    env = os.environ.copy()
    env["STREAMLIT_SERVER_PORT"] = str(port)
    env["STREAMLIT_SERVER_ADDRESS"] = host
    run_cmd([sys.executable, "-m", "streamlit", "run", "demo/ai_research_assistant.py"],
            background=True, env=env)
    time.sleep(3)
    print(f"   Demo PID: {PROCESSES[-1].pid}")


def start_frontend_preview(port=3000):
    """Serve Next.js static export for preview."""
    print(f"🌐 Serving Next.js static build on http://localhost:{port}")
    # Use Python's http.server for simplicity
    run_cmd([sys.executable, "-m", "http.server", str(port)],
            cwd=ROOT / "frontend" / "out", background=True)
    time.sleep(1)
    print(f"   Frontend preview PID: {PROCESSES[-1].pid}")


def build_desktop():
    """Build Tauri desktop app."""
    print("🦀 Building Tauri desktop app (release)...")
    tauri_dir = ROOT / "frontend" / "src-tauri"
    result = run_cmd(["cargo", "build", "--release"], cwd=tauri_dir)
    if result.returncode == 0:
        binary = tauri_dir / "target" / "release" / "pramaan-desktop"
        print(f"✅ Desktop binary built: {binary}")
        return binary
    else:
        print("❌ Build failed")
        return None


def run_desktop():
    """Run Tauri desktop app."""
    binary = ROOT / "frontend" / "src-tauri" / "target" / "release" / "pramaan-desktop"
    if not binary.exists():
        binary = ROOT / "frontend" / "src-tauri" / "target" / "debug" / "pramaan-desktop"
    if not binary.exists():
        print("❌ Desktop binary not found. Run with --build-desktop first.")
        return

    print(f"🖥️  Launching Pramaan Desktop App...")
    run_cmd([str(binary)], background=True)
    print(f"   Desktop PID: {PROCESSES[-1].pid}")


def run_doctor():
    """Run health check."""
    from src.cli import cmd_doctor
    import argparse
    return cmd_doctor(argparse.Namespace(fix=False))


def cleanup():
    """Clean up background processes."""
    for proc in PROCESSES:
        try:
            proc.terminate()
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
        except Exception:
            pass


def signal_handler(sig, frame):
    print("\n🛑 Shutting down...")
    cleanup()
    sys.exit(0)


def interactive_menu():
    """Interactive menu for choosing what to run."""
    while True:
        print("\n" + "=" * 50)
        print("  PRAMAAN LOCAL LAUNCHER")
        print("=" * 50)
        print("  1. 🔧 First-time setup (fetch data, build frontend, build desktop)")
        print("  2. 🌐 Start FastAPI backend only (port 8000)")
        print("  3. 🔬 Start AI Research Assistant demo only (port 8501)")
        print("  4. 🌐 Start Next.js static preview only (port 3000)")
        print("  5. 🖥️  Build & run Tauri desktop app")
        print("  6. 🚀 Start ALL services (backend + demo + frontend preview)")
        print("  7. 🏥 Run health check (doctor)")
        print("  8. 📦 Run CLI commands (pramaan fetch/run/validate/...)")
        print("  0. Exit")
        print("-" * 50)

        choice = input("Select option: ").strip()

        if choice == "1":
            setup_all()
        elif choice == "2":
            start_backend()
            input("\nPress Enter to stop backend...")
            cleanup()
        elif choice == "3":
            start_demo()
            input("\nPress Enter to stop demo...")
            cleanup()
        elif choice == "4":
            start_frontend_preview()
            input("\nPress Enter to stop preview...")
            cleanup()
        elif choice == "5":
            build_desktop()
            run_desktop()
            input("\nPress Enter to stop desktop...")
            cleanup()
        elif choice == "6":
            print("\n🚀 Starting ALL services...")
            start_backend()
            start_demo()
            start_frontend_preview()
            print("\n✅ All services running!")
            print("   Backend:       http://127.0.0.1:8000")
            print("   AI Demo:       http://localhost:8501")
            print("   Frontend:      http://localhost:3000")
            print("   API Docs:      http://127.0.0.1:8000/docs")
            print("\nPress Ctrl+C to stop all services...")
            try:
                while True:
                    time.sleep(1)
            except KeyboardInterrupt:
                cleanup()
        elif choice == "7":
            run_doctor()
        elif choice == "8":
            print("\nAvailable CLI commands:")
            print("  pramaan fetch")
            print("  pramaan run --strategy sma --fast 20 --slow 50")
            print("  pramaan validate --strategy momentum")
            print("  pramaan report --run-id <uuid>")
            print("  pramaan demo")
            print("  pramaan serve")
            print("  pramaan doctor")
            input("\nPress Enter to continue...")
        elif choice == "0":
            break
        else:
            print("Invalid choice")


def main():
    parser = argparse.ArgumentParser(description="Pramaan Local Launcher")
    parser.add_argument("--setup", action="store_true", help="First-time setup")
    parser.add_argument("--backend", action="store_true", help="Start FastAPI backend")
    parser.add_argument("--demo", action="store_true", help="Start AI Research Assistant demo")
    parser.add_argument("--frontend", action="store_true", help="Start Next.js static preview")
    parser.add_argument("--desktop", action="store_true", help="Build & run Tauri desktop app")
    parser.add_argument("--build-desktop", action="store_true", help="Build Tauri desktop app only")
    parser.add_argument("--all", action="store_true", help="Start all services")
    parser.add_argument("--doctor", action="store_true", help="Run health check")
    parser.add_argument("--host", default="127.0.0.1", help="Backend host")
    parser.add_argument("--port", type=int, default=8000, help="Backend port")
    parser.add_argument("--demo-port", type=int, default=8501, help="Demo port")
    parser.add_argument("--frontend-port", type=int, default=3000, help="Frontend preview port")

    args = parser.parse_args()

    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    # Check prereqs
    issues = check_prereqs()
    if issues and not args.setup:
        print("⚠️  Prerequisites not met:")
        for issue in issues:
            print(f"   - {issue}")
        print("\nRun with --setup to fix, or install manually.")
        if not (args.backend or args.demo or args.frontend or args.desktop or args.build_desktop or args.all or args.doctor):
            return 1

    if args.setup:
        setup_all()
        return 0

    if args.doctor:
        return run_doctor()

    if args.build_desktop:
        build_desktop()
        return 0

    if args.desktop:
        build_desktop()
        run_desktop()
        # Keep running
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            cleanup()
        return 0

    if args.backend:
        start_backend(args.host, args.port)
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            cleanup()
        return 0

    if args.demo:
        start_demo("localhost", args.demo_port)
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            cleanup()
        return 0

    if args.frontend:
        start_frontend_preview(args.frontend_port)
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            cleanup()
        return 0

    if args.all:
        start_backend(args.host, args.port)
        start_demo("localhost", args.demo_port)
        start_frontend_preview(args.frontend_port)
        print("\n✅ All services running!")
        print(f"   Backend:       http://{args.host}:{args.port}")
        print(f"   API Docs:      http://{args.host}:{args.port}/docs")
        print(f"   AI Demo:       http://localhost:{args.demo_port}")
        print(f"   Frontend:      http://localhost:{args.frontend_port}")
        print("\nPress Ctrl+C to stop all services...")
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            cleanup()
        return 0

    # No args → interactive menu
    interactive_menu()
    return 0


if __name__ == "__main__":
    sys.exit(main())