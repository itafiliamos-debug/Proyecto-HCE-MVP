"""
Dashboard clínico de la Plataforma HCE MVP conectado a SQLite.

Integra 5 vistas mediante pestañas:
1. Resumen general (KPIs, dona Plotly, tendencias y detalle filtrable)
2. Pacientes (directorio y búsqueda por nombre/ID)
3. Ficha e historial (mediciones y evolución por paciente)
4. Seguridad y arquitectura (controles previstos e interoperabilidad)
5. Resumen (vista ejecutiva consolidada de toda la plataforma)
"""

import textwrap
import pandas as pd
import plotly.express as px
import streamlit as st

from src.persistencia.alertas import listar_alertas
from src.persistencia.pacientes import listar_pacientes
from src.persistencia.transmisiones import listar_transmisiones
from src.persistencia.usuarios import (
    ROLES_VALIDOS,
    listar_usuarios,
    registrar_usuario,
)
from src.procesamiento.procesamiento import (
    cargar_resultados,
    ejecutar_procesamiento,
)


def _tarjeta_kpi(titulo: str, valor: str | int, subtitulo: str, color_borde: str) -> None:
    """Renderiza una tarjeta KPI uniforme con borde lateral de color y tamaño adaptable."""
    texto_valor = str(valor)
    tamano_fuente = "17px" if len(texto_valor) > 12 else "25px"

    st.html(
        textwrap.dedent(f"""
            <div style="
                background: #FFFFFF;
                padding: 15px 16px;
                border-radius: 14px;
                border: 1px solid #E1EAF0;
                border-left: 6px solid {color_borde};
                box-shadow: 0 4px 12px rgba(16, 43, 64, 0.06);
                margin-bottom: 10px;
                min-height: 126px;
                display: flex;
                flex-direction: column;
                justify-content: space-between;
                box-sizing: border-box;
            ">
                <div style="color: #64748B; font-size: 12px; font-weight: 600;">
                    {titulo}
                </div>
                <div style="
                    color: #102B40;
                    font-size: {tamano_fuente};
                    font-weight: 700;
                    line-height: 1.25;
                    margin: 6px 0;
                    overflow-wrap: break-word;
                    word-break: break-word;
                ">
                    {texto_valor}
                </div>
                <div style="color: #64748B; font-size: 11px;">
                    {subtitulo}
                </div>
            </div>
        """)
    )


def _estilo_semaforo(fila: pd.Series) -> list[str]:
    """Aplica color de fondo por fila según el estado del semáforo clínico."""
    estado = str(fila.get("estado_revision", ""))
    if estado == "EMERGENCIA_ATENDIDA":
        return ["background-color: #FEE2E2; color: #7F1D1D; font-weight: 600;"] * len(fila)
    if estado == "PRECAUCION_ATENDIDA":
        return ["background-color: #FEF3C7; color: #78350F; font-weight: 600;"] * len(fila)
    if estado == "NORMAL":
        return ["background-color: #DCFCE7; color: #14532D;"] * len(fila)
    return [""] * len(fila)


def _preparar_dataframe(resultados: list[dict]) -> pd.DataFrame:
    """Normaliza las columnas de mediciones para su análisis y visualización."""
    df = pd.DataFrame(resultados)
    if df.empty:
        return df

    defaults = {
        "estado_revision": "SIN CLASIFICAR",
        "id_paciente": "NO IDENTIFICADO",
        "nombre_paciente": "Sin nombre",
        "origen": "NO ESPECIFICADO",
        "sintomas": "—",
    }
    for col, valor in defaults.items():
        if col not in df.columns:
            df[col] = valor
        df[col] = df[col].fillna(valor).astype(str)

    df["etiqueta_paciente"] = df["nombre_paciente"] + " (" + df["id_paciente"] + ")"
    return df


# ==========================================
# PESTAÑA 1: RESUMEN GENERAL
# ==========================================

def _tab_resumen_general(df: pd.DataFrame) -> None:
    if df.empty:
        st.info(
            "No hay registros clínicos todavía. Usa el módulo **Captura** "
            "o ejecuta el simulador en **Comunicación IoT**."
        )
        return

    st.markdown("#### Filtros de consulta")
    f1, f2, f3 = st.columns(3)

    with f1:
        pacientes = ["Todos"] + sorted(df["etiqueta_paciente"].unique().tolist())
        paciente_sel = st.selectbox("Paciente", pacientes, key="dash_filtro_paciente")

    with f2:
        origenes = ["Todos"] + sorted(df["origen"].unique().tolist())
        origen_sel = st.selectbox("Origen del registro", origenes, key="dash_filtro_origen")

    with f3:
        estados_disp = ["Todos"] + sorted(df["estado_revision"].unique().tolist())
        estado_sel = st.selectbox("Estado de revisión", estados_disp, key="dash_filtro_estado")

    df_filtrado = df.copy()
    if paciente_sel != "Todos":
        df_filtrado = df_filtrado[df_filtrado["etiqueta_paciente"] == paciente_sel]
    if origen_sel != "Todos":
        df_filtrado = df_filtrado[df_filtrado["origen"] == origen_sel]
    if estado_sel != "Todos":
        df_filtrado = df_filtrado[df_filtrado["estado_revision"] == estado_sel]

    st.divider()

    # KPIs con borde lateral de color
    estados = df_filtrado["estado_revision"]
    total_reg = len(df_filtrado)
    total_pac = df_filtrado["id_paciente"].nunique() if total_reg else 0
    total_rojas = int((estados == "EMERGENCIA_ATENDIDA").sum())
    total_amarillas = int((estados == "PRECAUCION_ATENDIDA").sum())
    total_verdes = int((estados == "NORMAL").sum())

    k1, k2, k3, k4, k5 = st.columns(5)
    with k1:
        _tarjeta_kpi("Registros totales", total_reg, "Mediciones filtradas", "#2563EB")
    with k2:
        _tarjeta_kpi("Pacientes", total_pac, "Con seguimiento", "#17465B")
    with k3:
        _tarjeta_kpi("🔴 Emergencia atendida", total_rojas, "Riesgo crítico", "#DC2626")
    with k4:
        _tarjeta_kpi("🟡 Precaución atendida", total_amarillas, "Remisión médica", "#D97706")
    with k5:
        _tarjeta_kpi("🟢 Normal", total_verdes, "Sin riesgo", "#0B9878")

    st.divider()

    # Gráficas Plotly
    g1, g2 = st.columns(2)

    with g1:
        with st.container(border=True):
            st.markdown("#### Distribución por semáforo clínico")
            conteo = df_filtrado["estado_revision"].value_counts().reset_index()
            conteo.columns = ["Estado", "Cantidad"]

            if not conteo.empty:
                fig_dona = px.pie(
                    conteo,
                    names="Estado",
                    values="Cantidad",
                    hole=0.55,
                    color="Estado",
                    color_discrete_map={
                        "NORMAL": "#0B9878",
                        "PRECAUCION_ATENDIDA": "#F59E0B",
                        "EMERGENCIA_ATENDIDA": "#DC2626",
                    },
                )
                fig_dona.update_layout(
                    margin=dict(t=20, b=20, l=10, r=10),
                    paper_bgcolor="rgba(0,0,0,0)",
                    legend_title_text="Clasificación",
                )
                st.plotly_chart(fig_dona, use_container_width=True)
            else:
                st.info("Sin datos para graficar.")

    with g2:
        with st.container(border=True):
            st.markdown("#### Comportamiento de presión arterial")
            if {"sistolica", "diastolica"}.issubset(df_filtrado.columns):
                presion = df_filtrado[["sistolica", "diastolica"]].copy()
                presion["sistolica"] = pd.to_numeric(presion["sistolica"], errors="coerce")
                presion["diastolica"] = pd.to_numeric(presion["diastolica"], errors="coerce")
                presion = presion.dropna().iloc[::-1].reset_index(drop=True)

                if not presion.empty:
                    presion["Toma"] = range(1, len(presion) + 1)
                    presion = presion.rename(
                        columns={
                            "sistolica": "Sistólica (mmHg)",
                            "diastolica": "Diastólica (mmHg)",
                        }
                    )
                    fig_linea = px.line(
                        presion,
                        x="Toma",
                        y=["Sistólica (mmHg)", "Diastólica (mmHg)"],
                        markers=True,
                        color_discrete_map={
                            "Sistólica (mmHg)": "#DC2626",
                            "Diastólica (mmHg)": "#2563EB",
                        },
                    )
                    fig_linea.update_layout(
                        margin=dict(t=20, b=20, l=10, r=10),
                        paper_bgcolor="rgba(0,0,0,0)",
                        plot_bgcolor="rgba(0,0,0,0)",
                        yaxis_title="mmHg",
                        legend_title_text="Indicador",
                    )
                    st.plotly_chart(fig_linea, use_container_width=True)
                else:
                    st.info("No hay valores numéricos de presión.")

    st.divider()
    st.markdown("#### Detalle de registros clínicos")
    columnas_detalle = [
        c
        for c in [
            "id_paciente",
            "nombre_paciente",
            "sistolica",
            "diastolica",
            "sintomas",
            "origen",
            "estado_revision",
            "observacion",
            "fecha_hora",
        ]
        if c in df_filtrado.columns
    ]
    st.dataframe(
        df_filtrado[columnas_detalle].style.apply(_estilo_semaforo, axis=1),
        use_container_width=True,
        hide_index=True,
    )


# ==========================================
# PESTAÑA 2: DIRECTORIO DE PACIENTES
# ==========================================

def _tab_pacientes(df: pd.DataFrame) -> None:
    st.markdown("#### Directorio de pacientes registrados en SQLite")
    pacientes = listar_pacientes(solo_activos=False)
    if not pacientes:
        st.info("No hay pacientes registrados en la base de datos.")
        return

    df_pac = pd.DataFrame(pacientes)
    if not df.empty:
        conteo_tomas = df.groupby("id_paciente").size().rename("total_mediciones")
        ultimo_estado = (
            df.groupby("id_paciente")["estado_revision"]
            .first()
            .rename("ultimo_estado")
        )
        df_pac = df_pac.merge(conteo_tomas, on="id_paciente", how="left")
        df_pac = df_pac.merge(ultimo_estado, on="id_paciente", how="left")
        df_pac["total_mediciones"] = df_pac["total_mediciones"].fillna(0).astype(int)
        df_pac["ultimo_estado"] = df_pac["ultimo_estado"].fillna("SIN MEDICIONES")
    else:
        df_pac["total_mediciones"] = 0
        df_pac["ultimo_estado"] = "SIN MEDICIONES"

    busqueda = st.text_input(
        "🔎 Buscar paciente por nombre o código (ej. PAC-001)",
        placeholder="Escribe un nombre o identificador...",
        key="dash_busqueda_paciente",
    )

    if busqueda.strip():
        termino = busqueda.strip()
        df_pac = df_pac[
            df_pac["nombre"].str.contains(termino, case=False, na=False)
            | df_pac["id_paciente"].str.contains(termino, case=False, na=False)
        ]

    st.caption(f"Mostrando **{len(df_pac)}** paciente(s) registrados.")
    st.dataframe(
        df_pac[
            [
                "id_paciente",
                "nombre",
                "fecha_registro",
                "total_mediciones",
                "ultimo_estado",
            ]
        ],
        use_container_width=True,
        hide_index=True,
    )


# ==========================================
# PESTAÑA 3: FICHA E HISTORIAL POR PACIENTE
# ==========================================

def _tab_ficha_paciente(df: pd.DataFrame) -> None:
    st.markdown("#### Ficha clínica e historial individual")
    pacientes = listar_pacientes(solo_activos=False)
    if not pacientes:
        st.info("No hay pacientes registrados.")
        return

    mapa = {f"{p['nombre']} ({p['id_paciente']})": p for p in pacientes}
    seleccion = st.selectbox(
        "Selecciona un paciente para consultar su historial",
        options=list(mapa.keys()),
        key="dash_ficha_seleccion",
    )
    paciente = mapa[seleccion]

    st.subheader(f"👤 {paciente['nombre']}")
    st.caption(
        f"ID Paciente: **{paciente['id_paciente']}** · "
        f"Fecha de alta: {paciente['fecha_registro']}"
    )

    if df.empty:
        st.info("Aún no existen mediciones registradas en el sistema.")
        return

    historial = df[df["id_paciente"] == paciente["id_paciente"]].copy()
    if historial.empty:
        st.warning("Este paciente aún no tiene mediciones registradas.")
        return

    ultima = historial.iloc[0]
    estado = ultima["estado_revision"]
    if estado == "EMERGENCIA_ATENDIDA":
        color_estado = "#DC2626"
        etiqueta_estado = "🔴 Emergencia atendida"
    elif estado == "PRECAUCION_ATENDIDA":
        color_estado = "#D97706"
        etiqueta_estado = "🟡 Precaución atendida"
    else:
        color_estado = "#0B9878"
        etiqueta_estado = "🟢 Normal"

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        _tarjeta_kpi(
            "Última presión arterial",
            f"{ultima['sistolica']}/{ultima['diastolica']}",
            "mmHg",
            color_estado,
        )
    with c2:
        _tarjeta_kpi(
            "Clasificación actual",
            etiqueta_estado,
            "Semáforo HCE",
            color_estado,
        )
    with c3:
        _tarjeta_kpi(
            "Canal de última toma",
            ultima["origen"],
            ultima["fecha_hora"],
            "#2563EB",
        )
    with c4:
        _tarjeta_kpi(
            "Total de tomas",
            len(historial),
            "Registros históricos",
            "#17465B",
        )

    st.markdown(f"**Últimos síntomas / hallazgos:** {ultima['sintomas']}")
    st.markdown(f"**Observación y gestión:** {ultima['observacion']}")
    st.divider()

    st.markdown("#### Historial completo del paciente")
    cols_hist = [
        c
        for c in [
            "id_registro",
            "sistolica",
            "diastolica",
            "sintomas",
            "origen",
            "estado_revision",
            "observacion",
            "fecha_hora",
        ]
        if c in historial.columns
    ]
    st.dataframe(
        historial[cols_hist].style.apply(_estilo_semaforo, axis=1),
        use_container_width=True,
        hide_index=True,
    )


# ==========================================
# PESTAÑA 4: SEGURIDAD Y ARQUITECTURA
# ==========================================

def _tab_seguridad() -> None:
    st.markdown("#### Controles de seguridad y gestión de usuarios en SQLite")
    usuario = st.session_state.get("usuario_actual", {})
    st.success(
        f"Sesión activa: **{usuario.get('nombre', 'Usuario')}** "
        f"({usuario.get('correo', '')}) · Perfil: **{usuario.get('rol', 'Académico')}**"
    )

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        _tarjeta_kpi("Hash de claves", "PBKDF2-SHA256", "310.000 iteraciones + Sal", "#0B9878")
    with c2:
        _tarjeta_kpi("Comparación", "Constant-Time", "Protección timing attack", "#2563EB")
    with c3:
        _tarjeta_kpi("Fuerza bruta", "Bloqueo 30s", "Máx. 5 intentos fallidos", "#DC2626")
    with c4:
        _tarjeta_kpi("Estándar HCE", "HL7 FHIR", "Interoperabilidad prevista", "#D97706")

    st.markdown("#### Usuarios registrados en la base de datos (`data/hce.db`)")
    usuarios_bd = listar_usuarios()
    if usuarios_bd:
        df_usr = pd.DataFrame(usuarios_bd)
        df_usr["ultimo_acceso"] = df_usr["ultimo_acceso"].fillna("Sin ingresos aún")
        st.dataframe(
            df_usr[["id_usuario", "nombre", "correo", "rol", "fecha_creacion", "ultimo_acceso"]],
            use_container_width=True,
            hide_index=True,
        )

    if usuario.get("rol") == "Administración":
        st.divider()
        st.markdown("#### Registrar nuevo usuario autorizado")
        with st.form("form_nuevo_usuario_hce"):
            u1, u2 = st.columns(2)
            nuevo_nombre = u1.text_input("Nombre completo", placeholder="Dra. Sofía Herrera")
            nuevo_correo = u2.text_input("Correo institucional", placeholder="sofia@hce.edu.co")

            u3, u4 = st.columns(2)
            nuevo_rol = u3.selectbox("Perfil / Rol", options=list(ROLES_VALIDOS))
            nueva_clave = u4.text_input("Contraseña inicial (mín. 6 caracteres)", type="password")

            crear_usr = st.form_submit_button("Crear usuario encriptado", type="primary")

        if crear_usr:
            try:
                creado = registrar_usuario(
                    correo=nuevo_correo,
                    nombre=nuevo_nombre,
                    rol=nuevo_rol,
                    password=nueva_clave,
                )
                st.success(
                    f"Usuario **{creado['nombre']}** ({creado['correo']}) registrado en SQLite "
                    "con contraseña encriptada."
                )
                st.rerun()
            except ValueError as err:
                st.error(str(err))
    else:
        st.info(
            "Inicia sesión con el perfil **Administración** (`admin@hce.edu.co`) "
            "para habilitar el registro de nuevos usuarios."
        )


# ==========================================
# PESTAÑA 5: RESUMEN CONSOLIDADO
# ==========================================

def _tab_resumen_consolidado(df: pd.DataFrame) -> None:
    st.markdown("#### Resumen ejecutivo consolidado de toda la plataforma")
    st.caption(
        "Integra en una sola vista la información de Pacientes, Captura clínica, "
        "Telemetría IoT LoRa, Alertas atendidas y Seguridad."
    )

    pacientes = listar_pacientes(solo_activos=False)
    alertas = listar_alertas()
    transmisiones = listar_transmisiones()

    total_pac = len(pacientes)
    total_med = len(df)
    total_alertas = len(alertas)
    total_tx = len(transmisiones)
    recibidos_tx = sum(1 for t in transmisiones if t.get("estado") == "RECIBIDO")
    tasa_entrega = round((recibidos_tx / total_tx) * 100, 1) if total_tx else 0.0

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        _tarjeta_kpi("Pacientes en HCE", total_pac, "Base maestra SQLite", "#17465B")
    with c2:
        _tarjeta_kpi("Mediciones clínicas", total_med, "Todos los canales", "#2563EB")
    with c3:
        _tarjeta_kpi("Alertas atendidas", total_alertas, "Amarillas y Rojas", "#DC2626")
    with c4:
        _tarjeta_kpi("Entrega IoT LoRa", f"{tasa_entrega}%", f"{recibidos_tx}/{total_tx} paquetes", "#0B9878")

    st.divider()
    col_izq, col_der = st.columns(2)

    with col_izq:
        with st.container(border=True):
            st.markdown("#### Registros por canal de origen")
            if not df.empty:
                por_origen = df["origen"].value_counts().reset_index()
                por_origen.columns = ["Origen", "Registros"]
                fig_origen = px.bar(
                    por_origen,
                    x="Origen",
                    y="Registros",
                    color="Origen",
                    text_auto=True,
                )
                fig_origen.update_layout(
                    showlegend=False,
                    margin=dict(t=20, b=20, l=10, r=10),
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                )
                st.plotly_chart(fig_origen, use_container_width=True)
            else:
                st.info("Aún no hay mediciones registradas.")

    with col_der:
        with st.container(border=True):
            st.markdown("#### Últimas alertas atendidas")
            if alertas:
                df_alertas = pd.DataFrame(alertas)[
                    ["id_paciente", "nombre_paciente", "nivel", "estado", "motivo"]
                ].head(5)
                st.dataframe(df_alertas, use_container_width=True, hide_index=True)
            else:
                st.success("No se han generado alertas clínicas hasta el momento.")

    st.divider()
    st.markdown("#### Consolidado reciente de actividad clínica")
    if not df.empty:
        cols_resumen = [
            c
            for c in [
                "id_paciente",
                "nombre_paciente",
                "sistolica",
                "diastolica",
                "sintomas",
                "origen",
                "estado_revision",
                "fecha_hora",
            ]
            if c in df.columns
        ]
        st.dataframe(
            df[cols_resumen].head(10).style.apply(_estilo_semaforo, axis=1),
            use_container_width=True,
            hide_index=True,
        )


# ==========================================
# FUNCIÓN PRINCIPAL DEL DASHBOARD
# ==========================================

def render_dashboard():
    col_titulo, col_actualizar = st.columns([4, 1], vertical_alignment="center")

    with col_titulo:
        st.subheader("Dashboard clínico")
        st.caption(
            "Panel integral de seguimiento, análisis y visualización "
            "de la plataforma HCE."
        )

    with col_actualizar:
        if st.button("⟳ Actualizar datos", use_container_width=True):
            with st.spinner("Actualizando información..."):
                ejecutar_procesamiento()
            st.success("Información actualizada.")

    resultados = cargar_resultados()
    df = _preparar_dataframe(resultados)

    tab_general, tab_pacientes, tab_ficha, tab_seguridad, tab_resumen = st.tabs(
        [
            "📊 Resumen general",
            "👥 Pacientes",
            "🩺 Ficha e historial",
            "🔒 Seguridad y arquitectura",
            "📑 Resumen",
        ]
    )

    with tab_general:
        _tab_resumen_general(df)

    with tab_pacientes:
        _tab_pacientes(df)

    with tab_ficha:
        _tab_ficha_paciente(df)

    with tab_seguridad:
        _tab_seguridad()

    with tab_resumen:
        _tab_resumen_consolidado(df)

    st.divider()
    st.caption(
        "Nota: este dashboard pertenece a un prototipo académico. "
        "Los datos son simulados y las clasificaciones corresponden "
        "a reglas ilustrativas del MVP, no a diagnósticos médicos."
    )