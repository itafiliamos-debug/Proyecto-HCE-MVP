"""
src/ui/login.py
Pantalla de acceso independiente para la Plataforma HCE MVP.
"""

import textwrap
import streamlit as st

USUARIOS_DEMO = {
    "medico@hce.edu.co": {
        "clave": "123456",
        "nombre": "Dr. Andrés Martínez",
        "rol": "Medicina",
    },
    "enfermeria@hce.edu.co": {
        "clave": "123456",
        "nombre": "Enf. Laura Gómez",
        "rol": "Enfermería",
    },
    "admin@hce.edu.co": {
        "clave": "123456",
        "nombre": "Coordinación HCE",
        "rol": "Administración",
    },
}


def render_login() -> None:
    """Renderiza la pantalla de inicio de sesión limpia antes de entrar a app.py."""
    st.markdown(
        """
        <style>
        section[data-testid="stSidebar"] { display: none; }
        div[data-testid="stSidebarCollapsedControl"] { display: none; }
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("<br>", unsafe_allow_html=True)
    _, centro, _ = st.columns([1.1, 1.8, 1.1])

    with centro:
        st.html(
            textwrap.dedent("""
                <div style="
                    background: linear-gradient(115deg, #102B40 0%, #17465B 60%, #0B9878 100%);
                    padding: 26px 24px;
                    border-radius: 16px;
                    color: white;
                    text-align: center;
                    margin-bottom: 18px;
                    box-shadow: 0 10px 25px rgba(16, 43, 64, 0.18);
                ">
                    <div style="font-size: 34px; margin-bottom: 6px;">🏥</div>
                    <h2 style="color: white; margin: 0; font-size: 22px;">
                        PLATAFORMA HCE INTEROPERABLE
                    </h2>
                    <p style="color: #D2E8F0; margin: 6px 0 0 0; font-size: 13px;">
                        Sistema de Monitoreo Clínico y Telemetría IoT · MVP
                    </p>
                </div>
            """)
        )

        with st.container(border=True):
            st.subheader("🔐 Inicio de sesión")
            st.caption("Ingresa tus credenciales institucionales para acceder al sistema.")

            with st.form("form_login_hce"):
                correo = st.text_input(
                    "Correo electrónico",
                    placeholder="medico@hce.edu.co",
                )
                clave = st.text_input(
                    "Contraseña",
                    type="password",
                    placeholder="••••••",
                )
                ingresar = st.form_submit_button(
                    "Ingresar a la plataforma",
                    type="primary",
                    use_container_width=True,
                )

            if ingresar:
                correo_limpio = correo.strip().lower()
                usuario = USUARIOS_DEMO.get(correo_limpio)

                if usuario and usuario["clave"] == clave:
                    st.session_state["autenticado"] = True
                    st.session_state["usuario_actual"] = {
                        "correo": correo_limpio,
                        "nombre": usuario["nombre"],
                        "rol": usuario["rol"],
                    }
                    st.rerun()
                else:
                    st.error("Correo o contraseña incorrectos. Verifica los datos de acceso.")

            st.info(
                "**Credenciales de demostración:**\n\n"
                "• **Médico:** `medico@hce.edu.co` | Clave: `123456`\n"
                "• **Enfermería:** `enfermeria@hce.edu.co` | Clave: `123456`"
            )

        st.caption(
            "Prototipo académico · Todos los datos clínicos y de pacientes son ficticios."
        )