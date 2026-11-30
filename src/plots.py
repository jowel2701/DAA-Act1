"""Gráficas del informe a partir de results/resultados.csv.

- Figura 1: tiempo de CPU y memoria pico de B y C en los pares grandes.
- Figura 2: tiempo de CPU de A, B y C en los pares pequeños (escala log). Si A
  agotó su límite, el tiempo de su ejecución única se marca con un punto hueco.
"""

from __future__ import annotations

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

RAIZ = Path(__file__).resolve().parents[1]
CARPETAS_FUENTES = (Path("C:/Windows/Fonts"), Path("/mnt/c/Windows/Fonts"))


def usar_calibri() -> None:
    """Usa Calibri (la fuente del informe) si está instalada; si no, la de matplotlib."""
    for carpeta in CARPETAS_FUENTES:
        fuentes = [carpeta / f for f in ("calibri.ttf", "calibrib.ttf")]
        if all(f.exists() for f in fuentes):
            for f in fuentes:
                font_manager.fontManager.addfont(str(f))
            plt.rcParams["font.family"] = "Calibri"
            plt.rcParams["font.size"] = 11
            return
RESULTADOS = RAIZ / "results" / "resultados.csv"
FIGURAS = RAIZ / "figures"

N_GRANDE = 100  # a partir de aquí se considera par "grande"
ESTILO = {
    "recursiva": ("A: recursiva directa", "#2ca02c", "^"),
    "dyv": ("B: divide y vencerás", "#1f77b4", "o"),
    "dinamica": ("C: dinámica tabular", "#d62728", "s"),
}
LIMITE_A_MS = 30_000


def leer() -> list[dict]:
    with RESULTADOS.open(encoding="utf-8") as f:
        filas = list(csv.DictReader(f))
    for fila in filas:
        fila["n"] = int(fila["n"])
        if fila["estado"] in ("ok", "una_ejecucion"):
            fila["cpu_ms"] = float(fila["cpu_ms_mediana"])
        if fila["estado"] == "ok":
            fila["mem_kib"] = float(fila["memoria_pico_kib"])
    return filas


def serie(filas: list[dict], algoritmo: str, grandes: bool) -> list[dict]:
    return sorted(
        (
            f for f in filas
            if f["algoritmo"] == algoritmo
            and f["estado"] == "ok"
            and (f["n"] >= N_GRANDE) == grandes
        ),
        key=lambda f: f["n"],
    )


def dibujar(ax, datos: list[dict], algoritmo: str, campo: str) -> None:
    etiqueta, color, marcador = ESTILO[algoritmo]
    ax.plot([d["n"] for d in datos], [d[campo] for d in datos],
            marker=marcador, color=color, label=etiqueta)


def figura_tiempo_memoria(filas: list[dict]) -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(8.4, 3.2))
    for algoritmo in ("dyv", "dinamica"):
        datos = serie(filas, algoritmo, grandes=True)
        dibujar(ax1, datos, algoritmo, "cpu_ms")
        dibujar(ax2, datos, algoritmo, "mem_kib")

    ax1.set_title("Tiempo de CPU")
    ax1.set_ylabel("Tiempo (ms)")
    ax2.set_title("Memoria pico (escala log)")
    ax2.set_ylabel("Memoria (KiB)")
    ax2.set_yscale("log")
    for ax in (ax1, ax2):
        ax.set_xlabel("Longitud de las cadenas (n)")
        ax.grid(True, alpha=0.3, which="both")
        ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(FIGURAS / "fig1_tiempo_memoria.png", dpi=200)
    plt.close(fig)


def figura_pares_pequenos(filas: list[dict]) -> None:
    fig, ax = plt.subplots(figsize=(6.0, 3.2))
    for algoritmo in ("recursiva", "dyv", "dinamica"):
        dibujar(ax, serie(filas, algoritmo, grandes=False), algoritmo, "cpu_ms")

    ax.axhline(LIMITE_A_MS, color="#7f7f7f", linestyle="--", linewidth=0.9)
    ax.text(0.01, LIMITE_A_MS * 1.25, "límite de 30 s", fontsize=8, color="#555555",
            transform=ax.get_yaxis_transform())

    # Primer tamaño en que A agota el límite: una sola ejecución, marcador hueco.
    unica = [f for f in filas if f["algoritmo"] == "recursiva" and f["estado"] == "una_ejecucion"]
    a_ok = serie(filas, "recursiva", grandes=False)
    if unica and a_ok:
        u, ultimo = unica[0], a_ok[-1]
        _, color, marcador = ESTILO["recursiva"]
        ax.plot([ultimo["n"], u["n"]], [ultimo["cpu_ms"], u["cpu_ms"]],
                color=color, linestyle="--", linewidth=1.2)
        ax.plot([u["n"]], [u["cpu_ms"]], marker=marcador, markersize=7,
                markerfacecolor="white", markeredgecolor=color, linestyle="none")
        ax.text(u["n"] + 0.35, u["cpu_ms"] / 25,
                f"1 ejecución:\n{u['cpu_ms'] / 1000:.0f} s",
                fontsize=8, color=color, ha="left")

    ax.set_yscale("log")
    maximo = max([LIMITE_A_MS] + [u["cpu_ms"] for u in unica])
    ax.set_ylim(top=maximo * 8)
    ax.set_title("Pares pequeños: crecimiento exponencial de A")
    ax.set_xlabel("Longitud de las cadenas (n)")
    ax.set_ylabel("Tiempo de CPU (ms, escala log)")
    ax.grid(True, alpha=0.3, which="both")
    ax.legend(frameon=False, loc="upper left", bbox_to_anchor=(0, 0.9))
    fig.tight_layout()
    fig.savefig(FIGURAS / "fig2_pares_pequenos.png", dpi=200)
    plt.close(fig)


def main() -> None:
    FIGURAS.mkdir(parents=True, exist_ok=True)
    usar_calibri()
    filas = leer()
    figura_tiempo_memoria(filas)
    figura_pares_pequenos(filas)
    print(f"Figuras escritas en {FIGURAS.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
