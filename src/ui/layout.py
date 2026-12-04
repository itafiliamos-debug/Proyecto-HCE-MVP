
"""
layout.py
Estructura general y navegación de la plataforma HCE MVP.
"""

import streamlit as st
import textwrap


# ==========================================
# 1. CONFIGURACIÓN DE NAVEGACIÓN
# ==========================================

MODULOS = {
    "Inicio": {
        "icono": "🏠",
        "descripcion": "Resumen general de la plataforma"
    },
    "Captura": {
        "icono": "📋",
        "descripcion": "Registro de información clínica"
    },
    "Comunicación IoT": {
        "icono": "📡",
        "descripcion": "Transmisión de datos mediante LoRa"
    },
    "Procesamiento y alertas": {
        "icono": "⚕️",
        "descripcion": "Procesamiento de datos y alertas"
    },
    "Visualización clínica": {
        "icono": "📊",
        "descripcion": "Indicadores y análisis clínico"
    }
}


# ==========================================
# 2. MENÚ LATERAL
# ==========================================

def render_sidebar():
    """
    Construye la barra lateral institucional
    y permite seleccionar el módulo.
    """

    with st.sidebar:

        # ----------------------------------
        # Identidad institucional
        # ----------------------------------

        html_identidad = textwrap.dedent("""
            <div style="padding: 12px 4px 20px 4px;">
                <div style="
                    display: flex;
                    align-items: center;
                    gap: 12px;
                ">
                    <div style="
                        background: #17465B;
                        border-radius: 12px;
                        width: 46px;
                        height: 46px;
                        display: flex;
                        align-items: center;
                        justify-content: center;
                        font-size: 25px;
                        flex-shrink: 0;
                    ">
                        ♥
                    </div>

                    <div>
                        <div style="
                            font-size: 17px;
                            font-weight: 700;
                            color: white;
                        ">
                            HCE INTEROPERABLE
                        </div>

                        <div style="
                            font-size: 11px;
                            color: #B8D1DE;
                        ">
                            Plataforma de monitoreo clínico
                        </div>
                    </div>
                </div>
            </div>
        """)

        st.html(html_identidad)

        st.divider()

        # ----------------------------------
        # Título del menú
        # ----------------------------------

        st.markdown(
            """
            <div style="
                color: #9BBACB;
                font-size: 11px;
                font-weight: 700;
                letter-spacing: 1.5px;
                margin-bottom: 10px;
            ">
                MENÚ PRINCIPAL
            </div>
            """,
            unsafe_allow_html=True
        )

        # ----------------------------------
        # Navegación entre módulos
        # ----------------------------------

        opcion = st.radio(
            "Seleccionar módulo",
            options=list(MODULOS.keys()),
            format_func=lambda x: (
                f"{MODULOS[x]['icono']}   {x}"
            ),
            key="hce_navegacion",
            label_visibility="collapsed"
        )

        st.divider()

        # ----------------------------------
        # Sesión activa e información inferior
        # ----------------------------------

        usuario = st.session_state.get("usuario_actual", {})
        nombre_usuario = usuario.get("nombre", "Usuario invitado")
        rol_usuario = usuario.get("rol", "Académico")

        html_estado = textwrap.dedent(f"""
            <div style="
                padding: 8px 4px;
                font-size: 12px;
                color: #B8D1DE;
            ">
                <div style="margin-bottom: 6px; color: #FFFFFF; font-weight: 600;">
                    👤 {nombre_usuario}
                </div>
                <div style="font-size: 11px; color: #9BBACB; margin-bottom: 10px;">
                    Perfil: {rol_usuario}
                </div>
                <div style="margin-bottom: 6px;">
                    <span style="color: #70DFC0;">●</span>
                    Sistema disponible
                </div>
                <div style="font-size: 10px; color: #829EAF;">
                    Proyecto HCE · MVP Académico
                </div>
            </div>
        """)

        st.html(html_estado)

        if st.button("🚪 Cerrar sesión", key="btn_cerrar_sesion", use_container_width=True):
            st.session_state["autenticado"] = False
            st.session_state.pop("usuario_actual", None)
            st.rerun()

    return opcion


# ==========================================
# 3. BARRA SUPERIOR DE CONTEXTO
# ==========================================

def volver_inicio():
    st.session_state["hce_navegacion"] = "Inicio"


def render_topbar(opcion):
    """
    Muestra el módulo seleccionado, su descripción
    y un acceso directo para volver al inicio.
    """

    descripcion = MODULOS.get(
        opcion, {}
    ).get("descripcion", "")

    col1, col2, col3 = st.columns(
        [2, 3, 1],
        gap="small"
    )

    with col1:

        st.caption(
            f"PLATAFORMA HCE / {opcion.upper()}"
        )

    with col2:

        html_descripcion = textwrap.dedent(f"""
            <div style="
                color: #64748B;
                font-size: 13px;
                margin-top: 1px;
                margin-bottom: 20px;
            ">
                {descripcion}
            </div>
        """)

        st.html(html_descripcion)

    with col3:

        col_inicio, col_estado = st.columns([1, 2])

        with col_inicio:

            st.button(
                "🏠",
                key="btn_volver_inicio",
                help="Volver a la pantalla principal",
                on_click=volver_inicio
            )

        with col_estado:

            html_estado = textwrap.dedent("""
                <div style="
                    text-align: right;
                    padding-top: 10px;
                    color: #0B9878;
                    font-size: 12px;
                    font-weight: 600;
                ">
                    ● MVP ACTIVO
                </div>
            """)

            st.html(html_estado)


# ==========================================
# 4. ESTRUCTURA GENERAL
# ==========================================

def render_layout():
    """
    Construye la navegación y la estructura
    general de la plataforma.

    Retorna el nombre del módulo seleccionado.
    """

    opcion = render_sidebar()

    render_topbar(opcion)

    return opcion