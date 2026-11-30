"""Punto de entrada único del proyecto.

Uso:
    python3 run.py            # pruebas + demostración rápida
    python3 run.py --bench    # banco de pruebas completo
    python3 run.py --figures  # figuras a partir de los resultados
    python3 run.py --full     # pruebas + demo + banco + figuras
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent


def ejecutar(argumentos: list[str]) -> None:
    entorno = os.environ.copy()
    entorno["PYTHONPATH"] = str(RAIZ / "src")
    subprocess.run([sys.executable, *argumentos], cwd=RAIZ, env=entorno, check=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Actividad 1 de DAA: LCS")
    parser.add_argument("--bench", action="store_true", help="ejecuta el banco de pruebas")
    parser.add_argument("--figures", action="store_true", help="genera las figuras")
    parser.add_argument("--full", action="store_true", help="todo: pruebas, demo, banco y figuras")
    args = parser.parse_args()

    print("== Pruebas de corrección ==", flush=True)
    ejecutar(["-m", "unittest", "discover", "-s", "tests", "-v"])
    print("\n== Demostración ==", flush=True)
    ejecutar(["src/demo.py"])

    if args.bench or args.full:
        print("\n== Banco de pruebas ==", flush=True)
        ejecutar(["src/benchmark.py"])
    if args.figures or args.full:
        print("\n== Figuras ==", flush=True)
        ejecutar(["src/plots.py"])


if __name__ == "__main__":
    main()
