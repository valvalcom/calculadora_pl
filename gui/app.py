import streamlit as st
import matplotlib.pyplot as plt
import numpy as np

from core.parser import parse_linear_problem
from core.solver_grafico import resolver_grafico
from core.solver_simplex import resolver_simplex

def ejecutar_gui_web():
    # Configuración de la página web
    st.set_page_config(
        page_title="Calculadora de Programación Lineal",
        page_icon="📐",
        layout="wide"
    )

    st.title("📐 Calculadora de Programación Lineal")
    st.markdown("Resuelve problemas de optimización mediante el **Método Gráfico** y el **Método Simplex**.")

    # =========================================================
    # BARRA LATERAL (SIDEBAR): ENTRADA DE DATOS
    # =========================================================
    st.sidebar.header("⚙️ Configuración del Problema")

    # Selección de Tipo
    tipo_opt = st.sidebar.selectbox("Tipo de Optimización", ["Maximizar (MAX)", "Minimizar (MIN)"])
    tipo_str = "max" if "MAX" in tipo_opt else "min"

    # Entrada de la Función Objetivo
    st.sidebar.subheader("1. Función Objetivo")
    fo_input = st.sidebar.text_input(
        "Coeficientes (ejemplo: 3x1 + 5x2)",
        value="3x1 + 5x2",
        help="Escribe la función objetivo con sus variables"
    )

    # Entrada de Restricciones
    st.sidebar.subheader("2. Restricciones")
    st.sidebar.caption("Ingresa una restricción por línea:")
    restricciones_input = st.sidebar.text_area(
        "Restricciones de desigualdad / igualdad",
        value="2x1 + 1x2 <= 8\n1x1 + 2x2 <= 10",
        height=120
    )

    st.sidebar.info("💡 Las restricciones de no negatividad (`x1, x2 >= 0`) se aplican automáticamente.")

    btn_resolver = st.sidebar.button("🚀 Resolver Problema", type="primary", use_container_width=True)

    # =========================================================
    # PANEL PRINCIPAL: RESULTADOS
    # =========================================================
    if btn_resolver or "ejecutado" in st.session_state:
        st.session_state["ejecutado"] = True

        # Reconstruir el texto del problema completo
        lineas_rest = restricciones_input.strip().split("\n")
        texto_completo = f"{tipo_str} = {fo_input}\n" + "\n".join(lineas_rest) + "\nx1, x2 >= 0"

        try:
            # 1. Parsear
            problema = parse_linear_problem(texto_completo)

            st.success("✅ Problema procesado correctamente")

            # Crear pestañas para organizar la visualización
            tab_grafico, tab_simplex, tab_modelo = st.tabs(["📊 Método Gráfico", "📋 Método Simplex", "📝 Modelo Formal"])

            # -----------------------------------------------------
            # TAB 1: MÉTODO GRÁFICO
            # -----------------------------------------------------
            with tab_grafico:
                res_grafico = resolver_grafico(problema)

                if res_grafico.estado == "OPTIMO":
                    col1, col2 = st.columns([2, 1])

                    with col1:
                        # Dibujar gráfico con Matplotlib
                        fig, ax = plt.subplots(figsize=(6, 4.5))

                        # Obtener rangos para los ejes
                        pts_x = [p.x for p in res_grafico.vertices_factibles] if res_grafico.vertices_factibles else [0, 10]
                        pts_y = [p.y for p in res_grafico.vertices_factibles] if res_grafico.vertices_factibles else [0, 10]
                        
                        max_x = max(pts_x + [10]) * 1.3
                        max_y = max(pts_y + [10]) * 1.3
                        x_vals = np.linspace(0, max_x, 200)

                        # Trazar Restricciones
                        for idx, r in enumerate(problema.restricciones):
                            a = r.coeffs.get("x1", 0.0)
                            b = r.coeffs.get("x2", 0.0)
                            c = r.rhs

                            if b != 0:
                                y_vals = (c - a * x_vals) / b
                                ax.plot(x_vals, y_vals, label=f"R{idx+1}: {a}x1 + {b}x2 {r.signo} {c}")
                            else:
                                x_const = c / a if a != 0 else 0
                                ax.axvline(x=x_const, color="orange", label=f"R{idx+1}: {a}x1 {r.signo} {c}")

                        # Sombrear Región Factible
                        if len(res_grafico.vertices_factibles) > 2:
                            poly_x = [p.x for p in res_grafico.vertices_factibles]
                            poly_y = [p.y for p in res_grafico.vertices_factibles]
                            ax.fill(poly_x, poly_y, color="#4da6ff", alpha=0.35, label="Región Factible")

                        # Punto Óptimo
                        if res_grafico.punto_optimo:
                            opt_x = res_grafico.punto_optimo.get("x1", 0.0)
                            opt_y = res_grafico.punto_optimo.get("x2", 0.0)
                            ax.plot(opt_x, opt_y, "ro", markersize=10, label=f"Óptimo (Z={res_grafico.valor_z})")

                        ax.set_xlim(0, max_x)
                        ax.set_ylim(0, max_y)
                        ax.set_xlabel("x1")
                        ax.set_ylabel("x2")
                        ax.grid(True, linestyle="--", alpha=0.4)
                        ax.legend(loc="upper right", fontsize="small")

                        st.pyplot(fig)

                    with col2:
                        st.subheader("🎯 Resultado Óptimo")
                        st.metric(label="Valor Z (Óptimo)", value=f"{res_grafico.valor_z:.2f}")
                        
                        st.markdown("**Variables de Decisión:**")
                        for var, val in res_grafico.punto_optimo.items():
                            st.write(f"- **{var}** = `{val:.2f}`")

                        st.markdown("**Vértices Evalúados:**")
                        for p in res_grafico.vertices_factibles:
                            st.write(f"- `({p.x:.2f}, {p.y:.2f})`")

                else:
                    st.warning(f"Estado del problema: {res_grafico.estado}. {res_grafico.mensaje}")

            # -----------------------------------------------------
            # TAB 2: MÉTODO SIMPLEX
            # -----------------------------------------------------
            with tab_simplex:
                res_simplex = resolver_simplex(problema)

                st.subheader("📋 Resultados Algoritmo Simplex")
                st.write(f"**Estado:** `{res_simplex.estado}`")

                if res_simplex.estado == "OPTIMO":
                    col_s1, col_s2 = st.columns(2)
                    with col_s1:
                        st.metric(label="Valor Z Óptimo", value=f"{res_simplex.valor_z:.2f}")
                    with col_s2:
                        st.markdown("**Valores Finales:**")
                        for var, val in res_simplex.punto_optimo.items():
                            st.write(f"- `{var}` = **{val:.2f}**")
                else:
                    st.error(res_simplex.mensaje)

            # -----------------------------------------------------
            # TAB 3: MODELO FORMAL
            # -----------------------------------------------------
            with tab_modelo:
                st.subheader("Estructura interpretada por el sistema")
                st.code(texto_completo, language="text")

        except Exception as e:
            st.error(f"❌ Error al interpretar el problema: {str(e)}")

if __name__ == "__main__":
    ejecutar_gui_web()