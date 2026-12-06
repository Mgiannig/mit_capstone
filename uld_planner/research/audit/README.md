# Auditoría de los dos heurísticos (6-dic-2026)

Scripts de la auditoría del heurístico base (`packing/columns.py`) y del heurístico con mejora (`packing/rebuild.py`).
El informe está en `claude/auditoria-heuristicos.md`. Nada de esta carpeta modifica el paquete.

| Archivo | Qué hace |
|---|---|
| `indep.py` | Implementación independiente de los Algoritmos 1 y 2, escrita solo a partir del pseudocódigo de `claude/heuristicos-pseudocodigos.md`. No importa nada de `uld_planner` |
| `compare.py` | Compara, caja por caja, los planes del paquete con los de `indep.py` en los vuelos C1 a C4 |
| `cg.py` | Qué PAG terminan fuera de la tolerancia de centro de gravedad con el heurístico base (información completa y 30 órdenes de llegada) |
| `ejemplo_v2.py` | Dos ejemplos chicos del heurístico con mejora (A: no hay mejora; B: la reconstrucción con r_1 carga 4 cajas más) |
| `resultados/` | Salidas de las corridas del 6-dic-2026 |

Cómo se corre, desde `uld_planner/` (ver el encabezado de cada script):

    PYTHONPATH=src python research/audit/compare.py v0full C1,C2,C3,C4
    PYTHONPATH=src python research/audit/compare.py v0trucks C1,C2,C3,C4 0,1,2,3,4
    PYTHONPATH=src python research/audit/compare.py v2full C1
    PYTHONPATH=src python research/audit/compare.py v2mtrucks C1 0
    PYTHONPATH=src python research/audit/cg.py
    PYTHONPATH=src python research/audit/ejemplo_v2.py
