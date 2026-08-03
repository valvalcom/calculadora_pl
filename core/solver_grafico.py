import math
from typing import List, Tuple
from core.models import ProblemaPL, ResultadoSolucion, Punto2D

def resolver_grafico(problema: ProblemaPL) -> ResultadoSolucion:
    # Validar que sea un problema de máximo 2 variables
    vars_presentes = set(problema.objetivo.keys())
    for r in problema.restricciones:
        vars_presentes.update(r.coeffs.keys())
    
    if len(vars_presentes) > 2:
        return ResultadoSolucion(
            estado="ERROR",
            mensaje="El método gráfico solo soporta un máximo de 2 variables de decisión (x1 y x2)."
        )

    z_x1 = problema.objetivo.get("x1", 0.0)
    z_x2 = problema.objetivo.get("x2", 0.0)

    # Normalizar restricciones
    restricciones = problema.restricciones

    # --- 1. Hallar Intersecciones de Rectas ---
    puntos_candidatos: List[Punto2D] = []

    # Intersección entre pares de restricciones
    n = len(restricciones)
    for i in range(n):
        for j in range(i + 1, n):
            r1, r2 = restricciones[i], restricciones[j]
            a1, b1, c1 = r1.coeffs.get("x1", 0.0), r1.coeffs.get("x2", 0.0), r1.rhs
            a2, b2, c2 = r2.coeffs.get("x1", 0.0), r2.coeffs.get("x2", 0.0), r2.rhs

            det = a1 * b2 - a2 * b1
            if abs(det) > 1e-7:  # No son paralelas
                x = (c1 * b2 - c2 * b1) / det
                y = (a1 * c2 - a2 * c1) / det
                if x >= -1e-5 and y >= -1e-5:
                    puntos_candidatos.append(Punto2D(max(0.0, x), max(0.0, y)))

    # Intersecciones con ejes coordenados
    for r in restricciones:
        a, b, c = r.coeffs.get("x1", 0.0), r.coeffs.get("x2", 0.0), r.rhs
        if a != 0:
            x = c / a
            if x >= 0: puntos_candidatos.append(Punto2D(x, 0.0))
        if b != 0:
            y = c / b
            if y >= 0: puntos_candidatos.append(Punto2D(0.0, y))

    puntos_candidatos.append(Punto2D(0.0, 0.0))

    # --- 2. Filtrar Factibilidad ---
    def es_factible(p: Punto2D) -> bool:
        if p.x < -1e-5 or p.y < -1e-5:
            return False
        for r in restricciones:
            val = r.coeffs.get("x1", 0.0) * p.x + r.coeffs.get("x2", 0.0) * p.y
            if r.signo == "<=" and val > r.rhs + 1e-5: return False
            if r.signo == ">=" and val < r.rhs - 1e-5: return False
            if r.signo == "=" and abs(val - r.rhs) > 1e-5: return False
        return True

    factibles = [p for p in puntos_candidatos if es_factible(p)]

    # Eliminar duplicados
    factibles_unicos: List[Punto2D] = []
    for p in factibles:
        if not any(abs(p.x - u.x) < 1e-4 and abs(p.y - u.y) < 1e-4 for u in factibles_unicos):
            factibles_unicos.append(p)

    if not factibles_unicos:
        return ResultadoSolucion(estado="INFACTIBLE", mensaje="El problema no tiene región factible.")

    # Calcular Z para cada vértice
    for p in factibles_unicos:
        p.z = z_x1 * p.x + z_x2 * p.y

    # --- 3. Ordenar Vértices para Polígono Geometrico ---
    if len(factibles_unicos) > 2:
        cx = sum(p.x for p in factibles_unicos) / len(factibles_unicos)
        cy = sum(p.y for p in factibles_unicos) / len(factibles_unicos)
        factibles_unicos.sort(key=lambda p: math.atan2(p.y - cy, p.x - cx))

    # --- 4. Evaluar Óptimo ---
    if problema.tipo == "max":
        optimo = max(factibles_unicos, key=lambda p: p.z)
    else:
        optimo = min(factibles_unicos, key=lambda p: p.z)

    return ResultadoSolucion(
        estado="OPTIMO",
        punto_optimo={"x1": round(optimo.x, 4), "x2": round(optimo.y, 4)},
        valor_z=round(optimo.z, 4),
        vertices_factibles=factibles_unicos,
        mensaje="Solución óptima encontrada."
    )