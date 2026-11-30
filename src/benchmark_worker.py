"""Proceso aislado que mide una versión sobre un par concreto.

Se ejecuta desde ``benchmark.py`` para que cada medida tenga un proceso limpio:
así el tiempo de CPU y la memoria pico no arrastran el estado de otras pruebas.

- Tiempo: CPU del proceso (``time.process_time_ns``), mediana de N repeticiones.
- Memoria: pico del heap de Python con ``tracemalloc`` en una ejecución aparte,
  para que su sobrecoste no altere los tiempos (se omite con ``--sin-memoria``).
"""

from __future__ import annotations

import argparse
import json
import resource
import statistics
import time
import tracemalloc

from lcs_common import es_subsecuencia, generar_par, longitud_lcs
from lcs_dynamic import lcs_dynamic
from lcs_dyv import lcs_dyv
from lcs_recursive import lcs_recursive

ALGORITMOS = {
    "recursiva": lcs_recursive,
    "dyv": lcs_dyv,
    "dinamica": lcs_dynamic,
}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--algoritmo", required=True, choices=sorted(ALGORITMOS))
    parser.add_argument("--n", type=int, required=True)
    parser.add_argument("--semilla", type=int, required=True)
    parser.add_argument("--repeticiones", type=int, default=3)
    parser.add_argument("--sin-memoria", action="store_true",
                        help="no hace la ejecución extra con tracemalloc")
    args = parser.parse_args()

    fn = ALGORITMOS[args.algoritmo]
    a, b = generar_par(args.n, args.semilla)

    tiempos: list[float] = []
    solucion = ""
    for _ in range(args.repeticiones):
        t0 = time.process_time_ns()
        solucion = fn(a, b)
        t1 = time.process_time_ns()
        tiempos.append((t1 - t0) / 1_000_000.0)

    pico = None
    if not args.sin_memoria:
        tracemalloc.start()
        fn(a, b)
        _, pico = tracemalloc.get_traced_memory()
        tracemalloc.stop()

    # La solución debe ser subsecuencia común y de longitud máxima.
    if not (es_subsecuencia(solucion, a) and es_subsecuencia(solucion, b)):
        raise RuntimeError("la solución no es subsecuencia común")
    if len(solucion) != longitud_lcs(a, b):
        raise RuntimeError("la longitud no coincide con la referencia")

    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    print(
        json.dumps(
            {
                "estado": "ok",
                "cpu_ms_mediana": round(statistics.median(tiempos), 4),
                "cpu_ms_min": round(min(tiempos), 4),
                "memoria_pico_kib": "" if pico is None else round(pico / 1024.0, 3),
                "rss_pico_kib": rss,
                "longitud_lcs": len(solucion),
            }
        )
    )


if __name__ == "__main__":
    main()
