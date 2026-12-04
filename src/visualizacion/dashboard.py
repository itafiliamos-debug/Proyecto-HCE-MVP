"""Dashboard demostrativo del MVP HCE.
import pandas as pd

def render_dashboard():
    import streamlit as st
    from src.procesamiento.procesamiento import cargar_resultados, ejecutar_procesamiento
    st.subheader("Dashboard clínico demostrativo")
    st.caption("Datos ficticios y reglas no validadas para uso clínico.")
    if st.button("Actualizar datos del dashboard"):
        ejecutar_procesamiento()
        st.success("Datos actualizados.")
    resultados = cargar_resultados()
    if not resultados:
        st.info("No hay registros disponibles. Usa Captura o ejecuta el simulador LoRa.")
        return
    df = pd.DataFrame(resultados)
    estados = df.get("estado_revision", pd.Series(dtype=str))
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Registros", len(df))
    c2.metric("Revisión prioritaria", int((estados == "REVISION_PRIORITARIA").sum()))
    c3.metric("Revisión", int((estados == "REVISION").sum()))
    c4.metric("Sin alerta en reglas", int((estados == "SIN_ALERTA_EN_REGLAS_MVP").sum()))
    st.markdown("#### Registros por estado")
    st.bar_chart(estados.value_counts())
    cols = [c for c in ["id_paciente", "sistolica", "diastolica", "origen",
                        "estado_revision", "observacion"] if c in df.columns]
    st.markdown("#### Detalle de registros")
    st.dataframe(df[cols], use_container_width=True)"""


"""
Dashboard clínico demostrativo del MVP HCE.

Presenta indicadores, distribución de alertas, signos vitales
y detalle de registros ficticios.
"""

import pandas as pd
import streamlit as st

from src.procesamiento.procesamiento import (
    cargar_resultados,
    ejecutar_procesamiento
)


def render_dashboard():

    with st.container():
        col_titulo, col_actualizar = st.columns([4, 1], vertical_alignment="center")

        with col_titulo:
            # ==========================================
            # ENCABEZADO
            # ==========================================
            st.subheader("Dashboard clínico")  # Equivalente a H3
            st.caption(
                "Panel de seguimiento, análisis y visualización "
                "de los registros de la plataforma HCE."
            )

        with col_actualizar:
            # ==========================================
            # ACTUALIZACIÓN DE DATOS
            # ==========================================
            if st.button("⟳ Actualizar datos", use_container_width=True):
                with st.spinner("Actualizando información..."):
                    ejecutar_procesamiento()
                st.success("Información actualizada.")

    # ==========================================
    # CARGA DE RESULTADOS
    # ==========================================

    resultados = cargar_resultados()

    if not resultados:
        st.info(
            "No hay registros disponibles. "
            "Utiliza el módulo Captura o ejecuta el simulador LoRa."
        )
        return

    df = pd.DataFrame(resultados)

    # Normalización de campos utilizados

    if "estado_revision" not in df.columns:
        df["estado_revision"] = "SIN CLASIFICAR"

    if "id_paciente" not in df.columns:
        df["id_paciente"] = "NO IDENTIFICADO"

    if "nombre_paciente" not in df.columns:
        df["nombre_paciente"] = "Sin nombre"

    if "origen" not in df.columns:
        df["origen"] = "NO ESPECIFICADO"

    df["estado_revision"] = (
        df["estado_revision"]
        .fillna("SIN CLASIFICAR")
        .astype(str)
    )

    df["id_paciente"] = (
        df["id_paciente"]
        .fillna("NO IDENTIFICADO")
        .astype(str)
    )

    df["nombre_paciente"] = (
        df["nombre_paciente"]
        .fillna("Sin nombre")
        .astype(str)
    )

    df["origen"] = (
        df["origen"]
        .fillna("NO ESPECIFICADO")
        .astype(str)
    )

    df["etiqueta_paciente"] = (
        df["nombre_paciente"] + " (" + df["id_paciente"] + ")"
    )

    # ==========================================
    # FILTROS
    # ==========================================

    st.divider()
    st.subheader("Filtros de consulta")

    f1, f2, f3 = st.columns(3)

    with f1:
        pacientes = ["Todos"] + sorted(
            df["etiqueta_paciente"].unique().tolist()
        )

        paciente_seleccionado = st.selectbox(
            "Paciente",
            pacientes,
            key="dashboard_paciente"
        )

    with f2:
        origenes = ["Todos"] + sorted(
            df["origen"].unique().tolist()
        )

        origen_seleccionado = st.selectbox(
            "Origen del registro",
            origenes,
            key="dashboard_origen"
        )

    with f3:
        estados_disponibles = ["Todos"] + sorted(
            df["estado_revision"].unique().tolist()
        )

        estado_seleccionado = st.selectbox(
            "Estado de revisión",
            estados_disponibles,
            key="dashboard_estado"
        )

    # Aplicar filtros

    df_filtrado = df.copy()

    if paciente_seleccionado != "Todos":
        df_filtrado = df_filtrado[
            df_filtrado["etiqueta_paciente"] == paciente_seleccionado
        ]

    if origen_seleccionado != "Todos":
        df_filtrado = df_filtrado[
            df_filtrado["origen"] == origen_seleccionado
        ]

    if estado_seleccionado != "Todos":
        df_filtrado = df_filtrado[
            df_filtrado["estado_revision"] == estado_seleccionado
        ]

    st.divider()

    # ==========================================
    # INDICADORES PRINCIPALES
    # ==========================================

    st.subheader("Indicadores generales")

    total_registros = len(df_filtrado)

    total_pacientes = (
        df_filtrado["id_paciente"].nunique()
        if total_registros else 0
    )

    estados = df_filtrado["estado_revision"]

    total_prioritarias = int(
        (estados == "EMERGENCIA_ATENDIDA").sum()
    )

    total_revision = int(
        (estados == "PRECAUCION_ATENDIDA").sum()
    )

    total_sin_alerta = int(
        (estados == "NORMAL").sum()
    )

    k1, k2, k3, k4, k5 = st.columns(5)

    indicadores = [
        ("Registros", total_registros, "registros"),
        ("Pacientes", total_pacientes, "pacientes"),
        ("🔴 Emergencia atendida", total_prioritarias, "prioritaria"),
        ("🟡 Precaución atendida", total_revision, "revision"),
        ("🟢 Normal (sin riesgo)", total_sin_alerta, "normal")
    ]

    for columna, (titulo, valor, clave) in zip(
        [k1, k2, k3, k4, k5], indicadores
    ):
        with columna:
            with st.container(
                border=True,
                key=f"indicador_{clave}"
            ):
                st.metric(titulo, valor)

    # ==========================================
    # DISTRIBUCIÓN DE ESTADOS
    # ==========================================

    st.divider()
    st.subheader("Análisis de registros")

    grafica1, grafica2 = st.columns(2)

    with grafica1:

        with st.container(border=True):

            st.markdown("#### Distribución por estado")

            conteo_estados = (
                df_filtrado["estado_revision"]
                .value_counts()
            )

            if not conteo_estados.empty:
                st.bar_chart(
                    conteo_estados,
                    horizontal=False,
                    use_container_width=True
                )
            else:
                st.info("No hay datos para visualizar.")

    # ==========================================
    # COMPORTAMIENTO DE SIGNOS VITALES
    # ==========================================

    with grafica2:

        with st.container(border=True):

            st.markdown("#### Presión arterial registrada")

            columnas_presion = [
                columna
                for columna in ["sistolica", "diastolica"]
                if columna in df_filtrado.columns
            ]

            if columnas_presion:

                presion = df_filtrado[
                    columnas_presion
                ].copy()

                for columna in columnas_presion:
                    presion[columna] = pd.to_numeric(
                        presion[columna],
                        errors="coerce"
                    )

                presion = presion.dropna(how="all")

                if not presion.empty:

                    presion.columns = [
                        "Presión sistólica" if c == "sistolica"
                        else "Presión diastólica"
                        for c in presion.columns
                    ]

                    presion.insert(
                        0,
                        "Registro",
                        range(1, len(presion) + 1)
                    )

                    st.line_chart(
                        presion.set_index("Registro")
                    )

                    st.caption(
                        "Valores registrados en el orden de los datos filtrados."
                    )

                else:
                    st.info(
                        "No hay valores de presión arterial disponibles."
                    )

            else:
                st.info(
                    "No se encontraron columnas de presión arterial."
                )

    # ==========================================
    # DETALLE DE REGISTROS
    # ==========================================

    st.divider()
    st.subheader("Detalle de registros clínicos")

    columnas_detalle = [
        "id_paciente",
        "nombre_paciente",
        "sistolica",
        "diastolica",
        "sintomas",
        "origen",
        "estado_revision",
        "observacion",
        "fecha_hora"
    ]

    columnas_disponibles = [
        columna
        for columna in columnas_detalle
        if columna in df_filtrado.columns
    ]

    if not df_filtrado.empty:

        def _estilo_semaforo(fila):
            estado = str(fila.get("estado_revision", ""))
            if estado == "EMERGENCIA_ATENDIDA":
                return ["background-color: #FEE2E2; color: #7F1D1D; font-weight: 600;"] * len(fila)
            if estado == "PRECAUCION_ATENDIDA":
                return ["background-color: #FEF3C7; color: #78350F; font-weight: 600;"] * len(fila)
            if estado == "NORMAL":
                return ["background-color: #DCFCE7; color: #14532D;"] * len(fila)
            return [""] * len(fila)

        st.dataframe(
            df_filtrado[columnas_disponibles].style.apply(_estilo_semaforo, axis=1),
            use_container_width=True,
            hide_index=True
        )

        st.caption(
            f"Se muestran {len(df_filtrado)} registros "
            "según los filtros seleccionados."
        )

    else:
        st.info(
            "No se encontraron registros que coincidan con los filtros."
        )

    # ==========================================
    # NOTA INFORMATIVA
    # ==========================================

    st.divider()

    st.caption(
        "Nota: este dashboard pertenece a un prototipo académico. "
        "Los datos son simulados y las clasificaciones corresponden "
        "a reglas ilustrativas del MVP, no a diagnósticos médicos."
    )
