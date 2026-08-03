import re
from typing import Dict
from core.models import ProblemaPL, Restriccion

def parse_expression(expr: str) -> Dict[str, float]:
    """
    Parsea expresiones como "3x1 + 2x2 - x3", ".5x1", "-x2"
    """
    clean_expr = expr.replace(" ", "")
    regex = r"([+-]?(?:\d*\.\d+|\d+)?)\s*x_?(\d+)"
    
    matches = re.findall(regex, clean_expr, re.IGNORECASE)
    result = {}
    
    for coeff_str, var_idx in matches:
        var_name = f"x{var_idx}"
        if coeff_str == "" or coeff_str == "+":
            coeff = 1.0
        elif coeff_str == "-":
            coeff = -1.0
        else:
            coeff = float(coeff_str)
            
        result[var_name] = result.get(var_name, 0.0) + coeff
        
    return result

def parse_linear_problem(text: str) -> ProblemaPL:
    lines = [line.strip() for line in text.strip().split("\n") if line.strip()]
    if len(lines) < 2:
        raise ValueError("El problema debe incluir función objetivo y al menos una restricción.")

    # 1. PARSEAR FUNCIÓN OBJETIVO
    obj_line = lines[0]
    match_obj = re.match(r"^(max(?:imize)?|min(?:imize)?)\s*(?:z)?\s*[:=]?\s*(.+)$", obj_line, re.IGNORECASE)
    if not match_obj:
        raise ValueError("Formato de Función Objetivo inválido. Ejemplo: 'max = 3x1 + 2x2'")

    tipo = "max" if match_obj.group(1).lower().startswith("max") else "min"
    objetivo = parse_expression(match_obj.group(2))

    # 2. PARSEAR RESTRICCIONES
    restricciones = []
    for line in lines[1:]:
        # Ignorar restricciones de no negatividad (ej: x1, x2 >= 0)
        clean_line = line.replace(" ", "")
        if re.match(r"^(?:x\d+\s*,?\s*)+>=\s*0$", clean_line, re.IGNORECASE):
            continue

        match_rest = re.match(r"(.+?)(<=|>=|=)(.+)", line)
        if not match_rest:
            raise ValueError(f"Restricción inválida: '{line}'")

        lhs_str, signo, rhs_str = match_rest.groups()
        try:
            rhs = float(rhs_str.strip())
        except ValueError:
            raise ValueError(f"Lado derecho (RHS) no es numérico en: '{line}'")

        coeffs = parse_expression(lhs_str)
        restricciones.append(Restriccion(coeffs=coeffs, signo=signo, rhs=rhs))

    return ProblemaPL(tipo=tipo, objetivo=objetivo, restricciones=restricciones)