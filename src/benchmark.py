"""Banco de pruebas reproducible: tiempo de CPU y memoria pico por versión.

Cada medida se ejecuta en un proceso independiente (``benchmark_worker.py``)
para que el recolector de basura y las estructuras de una prueba no contaminen
la siguiente. Los pares se generan con semilla fija y se guardan en
``data/pairs.csv``.

- B y C se miden en todos los tamaños (8 a 1000 símbolos).
- A solo en tamaños pequeños. En el primer tamaño que supera su límite (30 s
  para las repeticiones más la medida de memoria) se lanza además una única
  ejecución sin medir memoria, con un límite mayor, para conocer su tiempo
  (estado ``una_ejecucion``). Los tamaños mayores se marcan ``no_ejecutado``.
"""

from __future__ import annotations

import csv
import json
import os
import platform
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

from lcs_common import generar_par

RAIZ = Path(__file__).resolve().parents[1]
TRABAJADOR = RAIZ / "src" / "benchmark_worker.py"
RESULTADOS = RAIZ / "results" / "resultados.csv"
PARES = RAIZ / "data" / "pairs.csv"
ENTORNO = RAIZ / "results" / "entorno.json"

SEMILLA_BASE = 20261128
TAMANOS_PEQUENOS = [8, 10, 12, 14, 16, 18, 20, 22]
TAMANOS_GRANDES = [100, 250, 500, 750, 1000]
REPETICIONES = {"recursiva": 3, "dyv": 5, "dinamica": 5}
LIMITE_SEGUNDOS = {"recursiva": 30, "dyv": 180, "dinamica": 180}
LIMITE_UNA_EJECUCION = 120  # segundos, para la ejecución única de A tras el timeout

CAMPOS = [
    "algoritmo",
    "n",
    "m",
    "semilla",
    "repeticiones",
    "estado",
    "cpu_ms_mediana",
    "cpu_ms_min",
    "memoria_pico_kib",
    "rss_pico_kib",
    "longitud_lcs",
]


def semilla_para(n: int) -> int:
    return SEMILLA_BASE + n


def fila_base(algoritmo: str, n: int, estado: str) -> dict:
    """Fila del CSV sin medidas (para timeout, error o caso no ejecutado)."""
    fila = dict.fromkeys(CAMPOS, "")
    fila.update(
        algoritmo=algoritmo,
        n=n,
        m=n,
        semilla=semilla_para(n),
        repeticiones=REPETICIONES[algoritmo],
        estado=estado,
    )
    return fila


def ejecutar_caso(algoritmo: str, n: int, *, una_ejecucion: bool = False) -> dict:
    """Mide un caso en un proceso aparte.

    Con ``una_ejecucion`` se hace una sola repetición sin medir memoria y con
    un límite mayor; la fila se marca con el estado ``una_ejecucion``.
    """
    repeticiones = 1 if una_ejecucion else REPETICIONES[algoritmo]
    limite = LIMITE_UNA_EJECUCION if una_ejecucion else LIMITE_SEGUNDOS[algoritmo]
    comando = [
        sys.executable,
        str(TRABAJADOR),
        "--algoritmo", algoritmo,
        "--n", str(n),
        "--semilla", str(semilla_para(n)),
        "--repeticiones", str(repeticiones),
    ]
    if una_ejecucion:
        comando.append("--sin-memoria")
    entorno = os.environ.copy()
    entorno["PYTHONPATH"] = str(RAIZ / "src")
    entorno["PYTHONHASHSEED"] = "0"
    try:
        cp = subprocess.run(
            comando,
            capture_output=True,
            text=True,
            timeout=limite,
            env=entorno,
            check=False,
        )
    except subprocess.TimeoutExpired:
        fila = fila_base(algoritmo, n, "timeout")
    else:
        if cp.returncode != 0:
            print(cp.stderr.strip(), file=sys.stderr)
            fila = fila_base(algoritmo, n, "error")
        else:
            fila = fila_base(algoritmo, n, "ok")
            fila.update(json.loads(cp.stdout.strip().splitlines()[-1]))
            if una_ejecucion:
                fila["estado"] = "una_ejecucion"
    fila["repeticiones"] = repeticiones
    return fila


def guardar_pares(tamanos: list[int]) -> None:
    PARES.parent.mkdir(parents=True, exist_ok=True)
    with PARES.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "n", "m", "semilla", "alfabeto", "a", "b"])
        for n in tamanos:
            a, b = generar_par(n, semilla_para(n))
            w.writerow([f"par_{n}", n, n, semilla_para(n), "ACGT", a, b])


def guardar_entorno() -> None:
    ENTORNO.parent.mkdir(parents=True, exist_ok=True)
    datos = {
        "fecha_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "python": sys.version,
        "plataforma": platform.platform(),
        "procesador": platform.processor() or "no disponible",
        "nucleos": os.cpu_count(),
    }
    ENTORNO.write_text(json.dumps(datos, indent=2, ensure_ascii=False), encoding="utf-8")


def comprobar_coherencia(filas: list[dict]) -> None:
    """Todas las versiones deben dar la misma longitud de LCS para cada par."""
    por_n: dict[int, set] = {}
    for fila in filas:
        if fila["estado"] in ("ok", "una_ejecucion"):
            por_n.setdefault(fila["n"], set()).add(fila["longitud_lcs"])
    distintas = {n: v for n, v in por_n.items() if len(v) > 1}
    if distintas:
        raise RuntimeError(f"longitudes distintas entre versiones: {distintas}")


def main() -> None:
    RESULTADOS.parent.mkdir(parents=True, exist_ok=True)
    guardar_pares(TAMANOS_PEQUENOS + TAMANOS_GRANDES)
    guardar_entorno()

    filas: list[dict] = []
    for algoritmo in ("dyv", "dinamica"):
        for n in TAMANOS_PEQUENOS + TAMANOS_GRANDES:
            print(f"[{algoritmo}] n={n} ...", flush=True)
            filas.append(ejecutar_caso(algoritmo, n))

    for pos, n in enumerate(TAMANOS_PEQUENOS):
        print(f"[recursiva] n={n} ...", flush=True)
        fila = ejecutar_caso("recursiva", n)
        filas.append(fila)
        if fila["estado"] != "ok":
            if fila["estado"] == "timeout":
                print(f"[recursiva] n={n}: una sola ejecución (límite {LIMITE_UNA_EJECUCION} s) ...",
                      flush=True)
                filas.append(ejecutar_caso("recursiva", n, una_ejecucion=True))
            filas += [fila_base("recursiva", r, "no_ejecutado") for r in TAMANOS_PEQUENOS[pos + 1:]]
            break

    comprobar_coherencia(filas)

    with RESULTADOS.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CAMPOS)
        w.writeheader()
        w.writerows(filas)

    print("\nResultados (CPU en ms, memoria en KiB):")
    print(f"{'algoritmo':<11}{'n':>6}{'estado':>14}{'cpu_ms':>12}{'mem_KiB':>12}{'LCS':>6}")
    for fila in filas:
        if fila["estado"] in ("ok", "una_ejecucion"):
            cpu = f"{float(fila['cpu_ms_mediana']):.2f}"
            mem = f"{float(fila['memoria_pico_kib']):.1f}" if fila["memoria_pico_kib"] != "" else "-"
            lcs = str(fila["longitud_lcs"])
        else:
            cpu = mem = lcs = "-"
        print(f"{fila['algoritmo']:<11}{fila['n']:>6}{fila['estado']:>14}{cpu:>12}{mem:>12}{lcs:>6}")
    print(f"\nEscrito {RESULTADOS.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
