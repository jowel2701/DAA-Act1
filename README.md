# DAA · Actividad 1: LCS con tres estrategias

Comparación de tres algoritmos que calculan la subsecuencia común más larga
(LCS) de dos cadenas:

| Versión | Fichero | Estrategia | Tiempo | Espacio |
|---|---|---|---|---|
| A | `src/lcs_recursive.py` | Recursión directa, sin memorización | O(2^(m+n)) | O(m + n) de pila |
| B | `src/lcs_dyv.py` | Divide y vencerás (Hirschberg) | Θ(m·n) | Lineal |
| C | `src/lcs_dynamic.py` | Programación dinámica tabular | Θ(m·n) | Θ(m·n) |

No se usa ninguna librería específica de LCS. Los algoritmos, las pruebas y el
banco de pruebas usan solo la biblioteca estándar; `matplotlib` se emplea
únicamente para dibujar las figuras.

## Requisitos

- Python 3.10 o superior (probado con 3.14).
- Para las figuras: `python3 -m pip install -r requirements.txt`.

## Ejecución con un solo comando

```bash
python3 run.py
```

Ejecuta las pruebas de corrección y una demostración rápida. Para reproducir
todos los experimentos y las figuras (unos cuatro minutos):

```bash
python3 run.py --full
```

| Comando | Qué hace |
|---|---|
| `python3 run.py` | Pruebas + demostración rápida |
| `python3 run.py --bench` | Banco de pruebas (pares de 8 a 1000 símbolos) |
| `python3 run.py --figures` | Figuras a partir de `results/resultados.csv` |
| `python3 run.py --full` | Todo lo anterior |
| `make`, `make full`, ... | Equivalentes, si `make` está instalado |

## Estructura

```
lcs/
├── run.py                    # Punto de entrada único
├── Makefile
├── requirements.txt
├── src/
│   ├── lcs_recursive.py      # Versión A
│   ├── lcs_dyv.py            # Versión B
│   ├── lcs_dynamic.py        # Versión C
│   ├── lcs_common.py         # Validación y generación de pares
│   ├── demo.py               # Demostración rápida
│   ├── benchmark.py          # Orquestador de medidas
│   ├── benchmark_worker.py   # Medida aislada de un caso
│   └── plots.py              # Figuras
├── tests/test_lcs.py         # 10 pruebas unitarias
├── data/pairs.csv            # Pares reproducibles (semilla fija)
├── results/
│   ├── resultados.csv        # Tiempo de CPU y memoria por caso
│   └── entorno.json          # Versión de Python y máquina
└── figures/
    ├── fig1_tiempo_memoria.png
    └── fig2_pares_pequenos.png
```

## Cómo se mide

- Cada caso se ejecuta en un proceso nuevo (`benchmark_worker.py`), para que una
  prueba no afecte a la siguiente.
- **Tiempo:** tiempo de CPU (`time.process_time_ns`), mediana de 5 repeticiones
  para B y C y de 3 para A.
- **Memoria:** pico del heap de Python con `tracemalloc`, en una ejecución
  aparte para no alterar los tiempos. `ru_maxrss` se guarda como referencia.
- **Datos:** pares de ADN aleatorios con semilla `20261128 + n`. Pares grandes
  de 100, 250, 500, 750 y 1000 símbolos (B y C) y pequeños de 8 a 22 (A, B y C).
- A se detiene en el primer tamaño que supera 30 s (repeticiones más medida de
  memoria). En ese tamaño se lanza además una única ejecución sin medir memoria,
  con un límite de 120 s, y se guarda con el estado `una_ejecucion`. Los tamaños
  mayores se marcan como `no_ejecutado`.
- En cada medida se comprueba que la solución es subsecuencia de ambas cadenas
  y que su longitud coincide con la referencia.

## Resultados principales

| n | LCS | B (ms) | C (ms) | B (KiB) | C (KiB) |
|---:|---:|---:|---:|---:|---:|
| 100 | 62 | 1.30 | 0.62 | 3.0 | 83 |
| 250 | 166 | 7.04 | 2.66 | 6.9 | 507 |
| 500 | 320 | 24.49 | 12.98 | 13.4 | 2 123 |
| 750 | 492 | 54.60 | 31.10 | 33.1 | 5 899 |
| 1000 | 641 | 95.81 | 57.31 | 59.7 | 11 721 |

C es entre 1,7 y 2,6 veces más rápida que B, pero B usa unas 200 veces menos
memoria con n = 1000. A tarda 1,1 s con n = 18; con n = 20 una sola ejecución
tarda 58 s. Los tiempos varían algo entre ejecuciones; las tendencias se
mantienen.

## Autor

Joel Ibarra · Diseño Avanzado de Algoritmos · Actividad 1 · 2026
