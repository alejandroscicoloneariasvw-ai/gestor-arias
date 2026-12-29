import json
from datetime import datetime
import streamlit as st

st.set_page_config(page_title="Arias Hnos. | Gestión de Ventas Pro", layout="wide")

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Segoe+UI:ital,wght@0,400;0,700;1,300&display=swap');
    html, body, [class*="css"], .stTextArea textarea { font-family: 'Segoe UI', sans-serif !important; font-size: 15px !important; }
    .firma-scicolone { font-style: italic; font-weight: 300; font-size: 14px; color: #6c757d; margin-top: -15px; margin-bottom: 20px; }
    .caja-previa { background-color: #f8f9fa; color: #111111; padding: 20px; border-radius: 12px; border: 1px solid #dcdcdc; white-space: pre-wrap; font-family: 'Segoe UI', sans-serif; }
    </style>
    """,
    unsafe_allow_html=True,
)

if "lista_precios" not in st.session_state:
    st.session_state.lista_precios = []
if "fecha_vigencia" not in st.session_state:
    st.session_state.fecha_vigencia = datetime.now().strftime("%d/%m/%Y")
if "ultimo_archivo_id" not in st.session_state:
    st.session_state.ultimo_archivo_id = None

ADJ_ASEGURADA_DEFAULT = "Adjudicación asegurada en Cuota 3 (40%) y Cuota 8 (30%)"
ADJ_2_5_9 = (
    "Adjudicación asegurada en 2do acto (30% + 12 cuotas puras), "
    "5to acto (30% + 6 cuotas puras) y noveno acto (30%)"
)


def tiene_adj_2_5_9(modelo: str) -> bool:
    m = str(modelo).upper().replace("-", "").replace(" ", "")
    return any(k in m for k in ("POLO", "TERA", "VIRTUS", "TCROSS"))


def es_femenino(modelo: str) -> bool:
    m = str(modelo).upper().replace("-", "").replace(" ", "")
    return "AMAROK" in m or "TCROSS" in m


def limpiar_nombre_modelo(raw_nombre: str) -> str:
    return str(raw_nombre).split("(")[0].strip().upper()


def parsear_numero(valor: str) -> int:
    limpio = str(valor).replace("$", "").replace(" ", "").strip()
    return int(float(limpio))


with st.sidebar:
    st.header("📥 Gestión de Datos")

    if st.button("🔄 Reiniciar datos cargados"):
        st.session_state.lista_precios = []
        st.session_state.ultimo_archivo_id = None
        st.rerun()

    modo = (
        st.radio("Acción:", ["Usar datos guardados", "Cargar planilla nueva"], horizontal=True)
        if st.session_state.lista_precios
        else "Cargar planilla nueva"
    )

    if modo == "Cargar planilla nueva":
        arc = st.file_uploader("Subir planilla .txt", type=["txt"])
        if arc is not None:
            archivo_id = f"{arc.name}_{arc.size}"
            if archivo_id != st.session_state.ultimo_archivo_id:
                try:
                    cont = arc.getvalue().decode("utf-8", errors="ignore")
                    temp = []
                    for linea in cont.splitlines():
                        l_strip = linea.strip()
                        if not l_strip:
                            continue
                        if "VIGENCIA" in l_strip.upper() and "/" in l_strip:
                            st.session_state.fecha_vigencia = l_strip.split(":", 1)[-1].strip()
                            continue
                        if "/" in l_strip and "," not in l_strip and len(l_strip) <= 12:
                            st.session_state.fecha_vigencia = l_strip
                            continue
                        partes = l_strip.split(",")
                        if len(partes) >= 8:
                            modelo_nombre = limpiar_nombre_modelo(partes[0])
                            if not modelo_nombre:
                                continue
                            adj_val = (
                                ADJ_2_5_9
                                if tiene_adj_2_5_9(modelo_nombre)
                                else ADJ_ASEGURADA_DEFAULT
                            )
                            temp.append({
                                "Modelo": modelo_nombre,
                                "VM": parsear_numero(partes[1]),
                                "Susc": parsear_numero(partes[2]),
                                "C1": parsear_numero(partes[3]),
                                "Adh": parsear_numero(partes[4]),
                                "C2_13": parsear_numero(partes[5]),
                                "CFin": parsear_numero(partes[6]),
                                "CPura": parsear_numero(partes[7]),
                                "Adj": adj_val,
                            })
                    st.session_state.lista_precios = temp
                    st.session_state.ultimo_archivo_id = archivo_id
                    st.rerun()
                except Exception as e:
                    st.error(f"Error al procesar el archivo .txt: {e}")

    if st.session_state.lista_precios:
        st.write("---")
        st.subheader("🛠️ Panel de Edición Total")
        m_sel_e = st.selectbox(
            "Seleccionar Modelo:", [a["Modelo"] for a in st.session_state.lista_precios]
        )
        d_e = next(a for a in st.session_state.lista_precios if a["Modelo"] == m_sel_e)

        with st.form("f_edit_total"):
            c_vm = st.number_input("Valor de la Unidad ($):", value=int(d_e["VM"]), step=1000)
            c_su = st.number_input("Suscripción a Financiación ($):", value=int(d_e["Susc"]), step=1000)
            c_c1 = st.number_input("Cuota Nº 1 ($):", value=int(d_e["C1"]), step=1000)
            c_ad = st.number_input("Beneficio / Adhesión ($):", value=int(d_e["Adh"]), step=1000)
            c_c2 = st.number_input("Cuotas 2 a 13 ($):", value=int(d_e["C2_13"]), step=1000)
            c_cf = st.number_input("Cuotas 14 a 84 ($):", value=int(d_e["CFin"]), step=1000)
            c_cp = st.number_input("Cuota Pura ($):", value=int(d_e["CPura"]), step=1000)

            if st.form_submit_button("💾 Guardar Datos del Modelo"):
                for item in st.session_state.lista_precios:
                    if item["Modelo"] == m_sel_e:
                        item.update({
                            "VM": int(c_vm),
                            "Susc": int(c_su),
                            "C1": int(c_c1),
                            "Adh": int(c_ad),
                            "C2_13": int(c_c2),
                            "CFin": int(c_cf),
                            "CPura": int(c_cp),
                        })
                st.success("Variables actualizadas")
                st.rerun()

if not st.session_state.lista_precios:
    st.title("👋 ¡Bienvenido!")
    st.info("Cargá la planilla de precios desde el panel lateral izquierdo para comenzar.")
    st.stop()

st.markdown("### 🚗 Arias Hnos. | Gestión de Presupuestos")
st.markdown('<div class="firma-scicolone">by Alejandro Ariel Scicolone</div>', unsafe_allow_html=True)

col1, col2 = st.columns([1, 2])
with col1:
    nombre_cliente = st.text_input("👤 Nombre del cliente (opcional):", placeholder="Ej: Ernesto")
with col2:
    mod_sel = st.selectbox(
        "🎯 Seleccioná el Modelo:", [a["Modelo"] for a in st.session_state.lista_precios]
    )

d = next(a for a in st.session_state.lista_precios if a["Modelo"] == mod_sel)
fmt = lambda x: f"{int(x):,}".replace(",", ".")

saludo = f"¡Hola {nombre_cliente.strip()}!" if nombre_cliente.strip() else "¡Hola!"
articulo = "de la" if es_femenino(d["Modelo"]) else "del"
monto_sin_debito = int(d["C1"])
ahorro_c1 = max(0, monto_sin_debito - int(d["Adh"]))

if ahorro_c1 > 0:
    texto_ingreso = (
        f"- Débito tarjeta: *${fmt(d['Adh'])}* (ahorrás *${fmt(ahorro_c1)}* vs. "
        f"${fmt(monto_sin_debito)} sin débito). Cuota 2 a los *60 días*."
    )
else:
    texto_ingreso = (
        f"- Débito tarjeta: *${fmt(d['Adh'])}* | Sin débito: *${fmt(monto_sin_debito)}*. "
        f"Cuota 2 a los *60 días*."
    )

if tiene_adj_2_5_9(d["Modelo"]):
    alic_30 = int(d["VM"] * 0.30)
    total_c2 = alic_30 + int(d["CPura"]) * 12
    total_c5 = alic_30 + int(d["CPura"]) * 6
    texto_adj = (
        "Adj. asegurada:\n"
        f"- 2do acto (30%+12 cp): *${fmt(total_c2)}*\n"
        f"- 5to acto (30%+6 cp): *${fmt(total_c5)}*\n"
        f"- 9no acto (30%): *${fmt(alic_30)}*"
    )
else:
    monto_c3 = int(d["VM"] * 0.40)
    monto_c8 = int(d["VM"] * 0.30)
    texto_adj = (
        f"- Adj. asegurada: Cuota 3 (40% = *${fmt(monto_c3)}*) o "
        f"Cuota 8 (30% = *${fmt(monto_c8)}*)."
    )

msj = (
    f"{saludo} Qué bueno charlar recién. Te paso el resumen {articulo} *{d['Modelo']}* "
    f"(Plan 70/30 — valor ${fmt(d['VM'])}):\n"
    f"🔹 *Ingreso hoy:* Cuota 1\n"
    f"{texto_ingreso}\n"
    f"🔹 *Cuotas y retiro:*\n"
    f"- C. 2 a 13: *${fmt(d['C2_13'])}* | C. 14 a 84: *${fmt(d['CFin'])}* "
    f"(C. pura: ${fmt(d['CPura'])}, adelanta/achica desde última cuota).\n"
    f"{texto_adj}\n"
    f"Licitación desde el mes próximo, toma de usado y cambio de modelo/versión.\n"
    f"🔹 *Beneficio:* *1er service bonificado*\n"
    f"¿Te sirve más con débito o sin débito para guardarte el cupo?"
)

st.subheader("👁️ Vista Previa del Presupuesto")
st.markdown(f'<div class="caja-previa">{msj}</div>', unsafe_allow_html=True)
st.write("")

js_msg = json.dumps(msj)
st.components.v1.html(
    f"""
<button onclick="copyToClipboard()" style="background-color: #007bff; color: white; border: none; padding: 15px; border-radius: 10px; font-weight: bold; width: 100%; font-size: 18px; cursor: pointer;">📋 COPIAR PARA WHATSAPP</button>
<script>
function copyToClipboard() {{
    const text = {js_msg};
    if (navigator.clipboard && window.isSecureContext) {{
        navigator.clipboard.writeText(text).then(() => alert('✅ ¡Copiado!'), () => fallbackCopy(text));
    }} else {{
        fallbackCopy(text);
    }}
}}
function fallbackCopy(text) {{
    const el = document.createElement('textarea');
    el.value = text;
    document.body.appendChild(el);
    el.select();
    document.execCommand('copy');
    document.body.removeChild(el);
    alert('✅ ¡Copiado!');
}}
</script>
""",
    height=80,
)
