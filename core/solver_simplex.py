import numpy as np
from typing import Dict
from core.models import ProblemaPL, ResultadoSolucion

def resolver_simplex(problema: ProblemaPL) -> ResultadoSolucion:
    """
    Algoritmo Simplex primal para restricciones tipo <=
    """
    # Identificar todas las variables de decisión
    vars_list = sorted(list(set(
        list(problema.objetivo.keys()) +
        [v for r in problema.restricciones for v in r.coeffs.keys()]
    )))

    num_vars = len(vars_list)
    num_rest = len(problema.restricciones)

    # Solo soporta por ahora restricciones <= para el simplex básico
    for r in problema.restricciones:
        if r.signo != "<=":
            return ResultadoSolucion(
                estado="ERROR",
                mensaje="Esta versión de Simplex Estándar requiere restricciones '<='. Use el método gráfico."
            )

    # Crear Matriz Tableau [Restricciones + Holguras | RHS]
    tableau = np.zeros((num_rest + 1, num_vars + num_rest + 1))

    # Llenar coeficientes de restricciones y holguras
    for i, r in enumerate(problema.restricciones):
        for j, var in enumerate(vars_list):
            tableau[i, j] = r.coeffs.get(var, 0.0)
        tableau[i, num_vars + i] = 1.0  # Variable de Holgura
        tableau[i, -1] = r.rhs

    # Llenar fila Z (Objetivo)
    # Para Max: Z - c1*x1 - c2*x2 = 0
    mult = -1.0 if problema.tipo == "max" else 1.0
    for j, var in enumerate(vars_list):
        tableau[-1, j] = mult * problema.objetivo.get(var, 0.0)

    # Iteraciones del Simplex
    max_iteraciones = 100
    for _ in range(max_iteraciones):
        fila_z = tableau[-1, :-1]

        # Condición de Parada
        if problema.tipo == "max" and np.all(fila_z >= -1e-7):
            break
        elif problema.tipo == "min" and np.all(fila_z <= 1e-7):
            break

        # Selección de columna pivote (Variable entrante)
        col_pivote = np.argmin(fila_z) if problema.tipo == "max" else np.argmax(fila_z)

        # Prueba de la Razón (Variable saliente)
        col_vals = tableau[:-1, col_pivote]
        rhs_vals = tableau[:-1, -1]

        razones = []
        for val_col, val_rhs in zip(col_vals, rhs_vals):
            if val_col > 1e-7:
                razones.append(val_rhs / val_col)
            else:
                razones.append(np.inf)

        if np.all(np.isinf(razones)):
            return ResultadoSolucion(estado="NO_ACOTADO", mensaje="La solución es no acotada (Z tiende a infinito).")

        fila_pivote = np.argmin(razones)

        # Operación de Pivoteo (Gauss-Jordan)
        pivote = tableau[fila_pivote, col_pivote]
        tableau[fila_pivote, :] /= pivote

        for i in range(tableau.shape[0]):
            if i != fila_pivote:
                factor = tableau[i, col_pivote]
                tableau[i, :] -= factor * tableau[fila_pivote, :]

    # Extraer Solución
    solucion: Dict[str, float] = {v: 0.0 for v in vars_list}
    for j, var in enumerate(vars_list):
        col = tableau[:, j]
        # Si es una columna básica (un '1' y el resto ceros)
        if np.count_nonzero(np.abs(col) < 1e-5) == len(col) - 1:
            idx_uno = np.where(np.abs(col - 1.0) < 1e-5)[0]
            if len(idx_uno) == 1 and idx_uno[0] < num_rest:
                solucion[var] = round(float(tableau[idx_uno[0], -1]), 4)

    valor_z = float(tableau[-1, -1])
    if problema.tipo == "max":
        valor_z = valor_z
    else:
        valor_z = -valor_z

    return ResultadoSolucion(
        estado="OPTIMO",
        punto_optimo=solucion,
        valor_z=round(valor_z, 4),
        mensaje="Simplex finalizado con éxito."
    )