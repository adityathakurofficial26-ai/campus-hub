"""One-command local/Codespaces demo launcher. Requires Python 3.10+."""
import argparse
import os
from pathlib import Path
import secrets
import subprocess
import sys
import venv


def main():
    if sys.version_info < (3, 10):
        raise SystemExit('Please install Python 3.10 or newer from https://www.python.org/downloads/')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=5000, help='Choose another port if 5000 is busy.')
    args = parser.parse_args()
    if not 1024 <= args.port <= 65535:
        parser.error('Use a port between 1024 and 65535.')
    root = Path(__file__).resolve().parent
    os.chdir(root)
    environment = root / '.venv'
    python = environment / ('Scripts/python.exe' if os.name == 'nt' else 'bin/python')
    try:
        if not python.exists():
            print('Creating a private Python environment...', flush=True)
            venv.EnvBuilder(with_pip=True).create(environment)
        check = subprocess.run([str(python), '-c', 'import flask, flask_sqlalchemy, dotenv, PIL'], capture_output=True)
        if check.returncode:
            print('Installing the project dependencies (internet needed on first launch)...', flush=True)
            subprocess.run([str(python), '-m', 'pip', 'install', '-r', 'requirements.txt'], check=True)
        settings = root / '.env'
        if not settings.exists():
            settings.write_text('SECRET_KEY=' + secrets.token_hex(32) + '\nDEMO_MODE=true\nCOOKIE_SECURE=false\n', encoding='utf-8')
        subprocess.run([str(python), '-m', 'flask', '--app', 'app:create_app', 'seed-demo'], check=True)
        cloud = os.getenv('CODESPACES', '').lower() == 'true'
        if cloud:
            print(f'In the Ports tab, find port {args.port} and choose Open in Browser. Keep port visibility Private.', flush=True)
        else:
            print(f'Open http://127.0.0.1:{args.port} in your browser. No signup is needed in local demo mode.', flush=True)
        print('Keep this terminal open. Press Ctrl+C to stop the app.', flush=True)
        subprocess.run([str(python), '-m', 'flask', '--app', 'app:create_app', 'run', '--host', '0.0.0.0' if cloud else '127.0.0.1', '--port', str(args.port)], check=True)
    except KeyboardInterrupt:
        print('\nCampus Hub stopped.')
    except (OSError, subprocess.CalledProcessError) as exc:
        print(f'Could not start Campus Hub: {exc}', file=sys.stderr)
        print('Check Python/pip installation and internet access. If the port is busy, try: python run_demo.py --port 5001', file=sys.stderr)
        raise SystemExit(1)


if __name__ == '__main__':
    main()
