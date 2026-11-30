"""Demostración rápida de las tres versiones (la ejecuta ``python3 run.py``)."""

from __future__ import annotations

import time

from lcs_common import es_subsecuencia, generar_par, longitud_lcs
from lcs_dynamic import lcs_dynamic
from lcs_dyv import lcs_dyv
from lcs_recursive import lcs_recursive


def ejecutar(nombre: str, fn, a: str, b: str) -> str:
    t0 = time.process_time()
    sol = fn(a, b)
    ms = (time.process_time() - t0) * 1000
    assert es_subsecuencia(sol, a) and es_subsecuencia(sol, b)
    assert len(sol) == longitud_lcs(a, b)
    muestra = sol if len(sol) <= 20 else sol[:17] + "..."
    print(f"{nombre:<24} longitud={len(sol):>4}  cpu={ms:8.2f} ms  LCS={muestra}")
    return sol


def main() -> None:
    print("Ejemplos de referencia")
    for a, b in (("AGGTAB", "GXTXAYB"), ("10010101", "010110110")):
        print(f"\nA = {a}\nB = {b}")
        ejecutar("A recursiva", lcs_recursive, a, b)
        ejecutar("B divide y vencerás", lcs_dyv, a, b)
        ejecutar("C dinámica tabular", lcs_dynamic, a, b)

    n = 500
    print(f"\nPar de {n} símbolos del banco de pruebas (A no se ejecuta: es exponencial)")
    a, b = generar_par(n, 20261128 + n)
    ejecutar("B divide y vencerás", lcs_dyv, a, b)
    ejecutar("C dinámica tabular", lcs_dynamic, a, b)


if __name__ == "__main__":
    main()
