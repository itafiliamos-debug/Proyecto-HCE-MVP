
"""
interfaz_lora.py
Panel visual de comunicación IoT - LoRa
Proyecto HCE MVP
"""

import json
from pathlib import Path
import textwrap
import pandas as pd
import streamlit as st

from src.lora.simulador_lora import main as ejecutar_simulacion


ROOT = Path(__file__).resolve().parents[2]
ARCHIVO_DATOS = ROOT / "datos_recibidos.json"


# --------------------------------------------------
# ESTILOS VISUALES
# --------------------------------------------------

def aplicar_estilos():

    st.markdown("""
    <style>

    /* Fondo general */
    .stApp {
        background-color: #F3F7FA;
    }

    /* Ocultar elementos innecesarios */
    #MainMenu {
        visibility: hidden;
    }

    footer {
        visibility: hidden;
    }

    /* Encabezado */
    .iot-header {
        background: linear-gradient(120deg, #10283D, #17465B);
        padding: 28px;
        border-radius: 16px;
        margin-bottom: 24px;
        color: white;
    }

    .iot-header h1 {
        color: white;
        font-size: 30px;
        margin: 12px 0 5px 0;
        font-weight: 700;
    }

    .iot-header p {
        color: #C3D8E2;
        font-size: 14px;
        margin-bottom: 0;
    }

    .iot-label {
        color: #61D6AE;
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 1.5px;
        text-transform: uppercase;
    }

    /* Tarjetas */
    div[data-testid="stMetric"] {
        background: white;
        padding: 18px;
        border-radius: 13px;
        border: 1px solid #E1EAF0;
        box-shadow: 0 2px 8px rgba(16, 40, 61, 0.04);
    }

    div[data-testid="stMetricLabel"] {
        color: #64748B;
        font-size: 13px;
    }

    div[data-testid="stMetricValue"] {
        color: #17344A;
        font-weight: 700;
    }

    /* Contenedores */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        border-radius: 13px;
    }

    /* Botones */
    .stButton > button {
        background-color: #087F68;
        color: white;
        border: none;
        border-radius: 9px;
        padding: 10px 20px;
        font-weight: 600;
        min-height: 43px;
    }

    .stButton > button:hover {
        background-color: #066653;
        color: white;
        border: none;
    }

    /* Tablas */
    div[data-testid="stDataFrame"] {
        border: 1px solid #E1EAF0;
        border-radius: 10px;
        overflow: hidden;
    }

    /* Separadores */
    hr {
        border-color: #E1EAF0;
    }

    </style>
    """, unsafe_allow_html=True)


# --------------------------------------------------
# CARGA DE DATOS
# --------------------------------------------------

def cargar_datos():

    if not ARCHIVO_DATOS.exists():
        return []

    try:
        with open(ARCHIVO_DATOS, "r", encoding="utf-8") as archivo:
            datos = json.load(archivo)

        return datos if isinstance(datos, list) else []

    except (json.JSONDecodeError, OSError):
        return []


# --------------------------------------------------
# ENCABEZADO
# --------------------------------------------------


def mostrar_encabezado():

    html = """
    <div class="iot-header">
        <div class="iot-label">HCE · INTERNET DE LAS COSAS</div>
        <h1>Comunicación IoT - LoRa</h1>
        <p>
            Supervisión de transmisión, recepción y calidad
            de comunicación de datos biométricos simulados.
        </p>
    </div>
    """

    st.markdown(html, unsafe_allow_html=True)

# --------------------------------------------------
# INDICADORES
# --------------------------------------------------

def mostrar_indicadores(resumen):

    st.subheader("Indicadores de comunicación")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Paquetes enviados",
        resumen["enviados"],
        help="Total de paquetes transmitidos."
    )

    col2.metric(
        "Paquetes recibidos",
        resumen["recibidos"],
        help="Paquetes que llegaron correctamente."
    )

    col3.metric(
        "Paquetes perdidos",
        resumen["perdidos"],
        help="Paquetes que no llegaron al receptor."
    )

    col4.metric(
        "Entrega efectiva",
        f'{resumen["tasa_entrega"]} %',
        help="Porcentaje de paquetes recibidos."
    )

    st.markdown("")

    col5, col6 = st.columns(2)

    col5.metric(
        "Latencia promedio",
        f'{resumen["latencia_promedio_ms"]} ms'
    )

    col6.metric(
        "Tasa de pérdida",
        f'{resumen["tasa_perdida"]} %'
    )


# --------------------------------------------------
# CONTROL DE TRANSMISIÓN
# --------------------------------------------------

def mostrar_control():

    st.subheader("Control de transmisión")

    with st.container(border=True):

        st.markdown(
            "**Configuración de paquetes**"
        )

        col1, col2 = st.columns([2, 1])

        with col1:

            cantidad = st.number_input(
                "Cantidad de paquetes por ejecución",
                min_value=1,
                max_value=500,
                value=10,
                step=1
            )

        with col2:

            st.markdown("<br>", unsafe_allow_html=True)

            iniciar = st.button(
                "Iniciar transmisión",
                type="primary",
                use_container_width=True
            )

        if iniciar:

            try:

                with st.spinner(
                    "Transmitiendo paquetes mediante LoRa..."
                ):

                    resumen = ejecutar_simulacion(
                        int(cantidad)
                    )

                    st.session_state["resumen_lora"] = resumen

                st.success(
                    "La simulación finalizó correctamente."
                )

                st.rerun()

            except Exception as error:

                st.error(
                    f"No fue posible ejecutar la simulación: {error}"
                )


# --------------------------------------------------
# ESTADO DE COMUNICACIÓN
# --------------------------------------------------

def mostrar_estado(resumen):

    st.subheader("Estado de comunicación")

    with st.container(border=True):

        if resumen:

            entrega = resumen["tasa_entrega"]

            if entrega >= 95:
                st.success(
                    "Recepción satisfactoria en esta ejecución."
                )

            elif entrega >= 80:
                st.warning(
                    "Se presentaron algunas pérdidas de paquetes."
                )

            else:
                st.error(
                    "La recepción presenta pérdidas importantes."
                )

            st.progress(
                resumen["recibidos"] / resumen["enviados"],
                text=f"Tasa de entrega: {entrega}%"
            )

            st.caption(
                f"Identificador de ejecución: "
                f'{resumen["id_ejecucion"]}'
            )

        else:

            st.info(
                "Pendiente de ejecutar una simulación."
            )


# --------------------------------------------------
# TABLA DE PAQUETES
# --------------------------------------------------

def mostrar_paquetes(datos, resumen):

    st.subheader("Registro de paquetes recibidos")

    if not datos:

        st.info(
            "Todavía no existen paquetes recibidos."
        )
        return

    df = pd.DataFrame(datos)

    # Mostrar solamente la última ejecución
    if resumen and "id_ejecucion" in df.columns:

        df = df[
            df["id_ejecucion"] == resumen["id_ejecucion"]
        ]

    columnas = [
        "id_paquete",
        "id_paciente",
        "sistolica",
        "diastolica",
        "timestamp_recepcion",
        "latencia_ms"
    ]

    columnas_disponibles = [
        columna for columna in columnas
        if columna in df.columns
    ]

    if df.empty:

        st.info(
            "No se encontraron paquetes de la última ejecución."
        )
        return

    with st.container(border=True):

        col1, col2 = st.columns([3, 1])

        col1.markdown("**Paquetes transmitidos correctamente**")

        col2.metric(
            "Registros",
            len(df)
        )

        st.dataframe(
            df[columnas_disponibles].sort_values(
                by="id_paquete",
                ascending=False
            ),
            use_container_width=True,
            hide_index=True
        )


# --------------------------------------------------
# DISTRIBUCIÓN DE PAQUETES
# --------------------------------------------------


def mostrar_distribucion(resumen, datos):

    if not resumen:
        return

    st.subheader("Análisis de transmisión")

    # Preparar datos de la última ejecución
    df = pd.DataFrame(datos)

    if "id_ejecucion" in df.columns:
        df = df[
            df["id_ejecucion"] == resumen["id_ejecucion"]
        ]

    col1, col2 = st.columns(2)

    # -----------------------------------------
    # GRÁFICO 1: PAQUETES RECIBIDOS Y PERDIDOS
    # -----------------------------------------

    with col1:

        with st.container(border=True):

            st.markdown("**Balance de paquetes**")

            balance = pd.DataFrame({
                "Estado": ["Recibidos", "Perdidos"],
                "Cantidad": [
                    resumen["recibidos"],
                    resumen["perdidos"]
                ]
            })

            st.bar_chart(
                balance.set_index("Estado"),
                color="#0B9878",
                height=280
            )

    # -----------------------------------------
    # GRÁFICO 2: SIGNOS VITALES
    # -----------------------------------------

    with col2:

        with st.container(border=True):

            st.markdown("**Presión arterial registrada**")

            if not df.empty and {
                "sistolica", "diastolica"
            }.issubset(df.columns):

                presion = df[
                    ["sistolica", "diastolica"]
                ].copy()

                presion.index = range(1, len(presion) + 1)
                presion.index.name = "Paquete"

                st.line_chart(
                    presion,
                    color=["#2563EB", "#0B9878"],
                    height=280
                )

                st.caption(
                    "Valores ficticios de presión arterial "
                    "por paquete recibido."
                )

            else:
                st.info("No hay datos de presión arterial disponibles.")

    # -----------------------------------------
    # GRÁFICO 3: LATENCIA
    # -----------------------------------------

    st.markdown("")

    with st.container(border=True):

        st.markdown("**Latencia de transmisión por paquete**")

        if not df.empty and "latencia_ms" in df.columns:

            latencia = df[
                ["id_paquete", "latencia_ms"]
            ].copy()

            latencia = latencia.set_index("id_paquete")

            st.bar_chart(
                latencia,
                color="#2563EB",
                height=250
            )

            st.caption(
                "Tiempo medido en milisegundos durante "
                "la transmisión simulada."
            )

        else:
            st.info("No hay mediciones de latencia disponibles.")


# --------------------------------------------------
# FUNCIÓN PRINCIPAL
# --------------------------------------------------

def render_lora():

    aplicar_estilos()
    mostrar_encabezado()

    resumen = st.session_state.get("resumen_lora")
    datos = cargar_datos()

    mostrar_control()

    st.divider()

    if resumen:

        mostrar_indicadores(resumen)
        mostrar_estado(resumen)

        st.divider()

        mostrar_distribucion(resumen, datos)

    else:

        st.info(
            "Ejecuta una simulación para visualizar "
            "los indicadores y gráficos de comunicación."
        )

    st.divider()

    mostrar_paquetes(datos, resumen)

    st.markdown("""
    <div style="
        text-align:center;
        color:#8495A3;
        font-size:12px;
        padding:20px;
    ">
        Plataforma HCE MVP · Módulo de comunicación IoT
        <br>
        Datos simulados con fines académicos.
    </div>
    """, unsafe_allow_html=True)