import json
from datetime import datetime
import streamlit as st

# --- CONFIGURACIÓN DE PÁGINA ---
st.set_page_config(page_title="Arias Hnos. | Gestión de Ventas Pro", layout="wide")

# --- ESTILOS ---
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Segoe+UI:ital,wght@0,400;0,700;1,300&display=swap');
    html, body, [class*="css"], .stTextArea textarea { font-family: 'Segoe UI', sans-serif !important; font-size: 15px !important; }
    .firma-scicolone { font-style: italic; font-weight: 300; font-size: 14px; color: #6c757d; margin-top: -15px; margin-bottom: 20px; }
    .caja-previa { background-color: #f8f9fa; color: #111111; padding: 20px; border-radius: 12px; border: 1px solid #dcdcdc; white-space: pre-wrap; font-family: 'Segoe UI', sans-serif; }
    .licitacion-chica { font-weight: 700; font-size: 13px; }
    </style>
    """,
    unsafe_allow_html=True,
)

# Inicialización de estados
if "lista_precios" not in st.session_state:
    st.session_state.lista_precios = []
if "fecha_vigencia" not in st.session_state:
    st.session_state.fecha_vigencia = datetime.now().strftime("%d/%m/%Y")
if "ultimo_archivo_id" not in st.session_state:
    st.session_state.ultimo_archivo_id = None

if "texto_cierre" not in st.session_state:
    st.session_state.texto_cierre = (
        "💳 *DATO CLAVE:* Podés abonar el beneficio con *Tarjeta de Crédito* para patear el pago 30 días. "
        "Además, la Cuota Nº 2 recién te llegará a los *60 días*. ¡Tenés un mes de gracia para acomodar tus gastos! 🚀\n\n"
        "⚠️ *IMPORTANTE:* Al momento de enviarte esto, solo me quedan *2 cupos disponibles* con estas condiciones "
        "de abonar un monto menor en la Cuota 1 y Suscripción. 💼✅\n\n"
        "🎁 Para asegurar la bonificación del *PRIMER SERVICIO DE MANTENIMIENTO* y el *POLARIZADO DE REGALO*, enviame ahora la foto de tu "
        "**DNI (frente y dorso)**. Yo reservo el cupo mientras terminás de decidirlo. ¡Arrancá tu nuevo auto! 🚙🏁🏆✅ ¿Te parece bien? 📝📲"
    )

ADJ_ASEGURADA_DEFAULT = "Adjudicación asegurada en Cuota 3 (40%) y Cuota 8 (30%)"
ADJ_POLO_TERA = "Adjudicación asegurada en Cuota 2 (30% + 12 cuotas puras), Cuota 5 (30% + 6 cuotas puras) y Cuota 9 (30%)"
TEXTO_USADO = "Tomamos usado."
TEXTO_LICITACION_WA = (
    "*Además contás con adjudicación por licitación a partir del mes que viene y en cualquier cuota que quieras realizarla.*"
)
TEXTO_LICITACION_HTML = (
    '<span class="licitacion-chica">Además contás con adjudicación por licitación a partir del mes que viene y en cualquier cuota que quieras realizarla.</span>'
)
ACLARACION_CUOTA_PURA = (
    "ℹ️ *Cuota Pura:* sirve para adelantar y achicar financiación desde atrás hacia adelante."
)


def es_polo_o_tera(modelo: str) -> bool:
    m = str(modelo).upper()
    return "POLO" in m or "TERA" in m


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
                    lineas = cont.splitlines()
                    temp = []
                    for linea in lineas:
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
                                ADJ_POLO_TERA
                                if es_polo_o_tera(modelo_nombre)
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
        modelos_disponibles = [a["Modelo"] for a in st.session_state.lista_precios]
        m_sel_e = st.selectbox("Seleccionar Modelo:", modelos_disponibles)
        d_e = next(a for a in st.session_state.lista_precios if a["Modelo"] == m_sel_e)
        adj_default_modelo = (
            ADJ_POLO_TERA if es_polo_o_tera(m_sel_e) else ADJ_ASEGURADA_DEFAULT
        )

        with st.form("f_edit_total"):
            c_vm = st.number_input("Valor de la Unidad ($):", value=int(d_e["VM"]), step=1000)
            c_su = st.number_input("Suscripción a Financiación ($):", value=int(d_e["Susc"]), step=1000)
            c_c1 = st.number_input("Cuota Nº 1 ($):", value=int(d_e["C1"]), step=1000)
            c_ad = st.number_input("Beneficio / Adhesión ($):", value=int(d_e["Adh"]), step=1000)
            c_c2 = st.number_input("Cuotas 2 a 13 ($):", value=int(d_e["C2_13"]), step=1000)
            c_cf = st.number_input("Cuotas 14 a 84 ($):", value=int(d_e["CFin"]), step=1000)
            c_cp = st.number_input("Cuota Pura ($):", value=int(d_e["CPura"]), step=1000)
            c_adj = st.text_input(
                "Adjudicación:", value=str(d_e.get("Adj") or adj_default_modelo)
            )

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
                            "Adj": c_adj,
                        })
                st.success("Variables actualizadas")
                st.rerun()

        st.write("---")
        st.subheader("✍️ Editar Cierre Persuasivo")
        nuevo_texto_cierre = st.text_area(
            "Cierre de Venta:", value=st.session_state.texto_cierre, height=300
        )
        if st.button("✅ Actualizar Cierre"):
            st.session_state.texto_cierre = nuevo_texto_cierre
            st.rerun()

# Mensaje de bienvenida
if not st.session_state.lista_precios:
    st.title("👋 ¡Bienvenido!")
    st.info(
        "Para comenzar, por favor **carga la planilla de precios** desde el panel lateral izquierdo para habilitar el gestor de presupuestos."
    )
    st.stop()

# Lógica principal
st.markdown("### 🚗 Arias Hnos. | Gestión de Presupuestos")
st.markdown('<div class="firma-scicolone">by Alejandro Ariel Scicolone</div>', unsafe_allow_html=True)

mod_sel = st.selectbox(
    "🎯 Seleccioná el Modelo:", [a["Modelo"] for a in st.session_state.lista_precios]
)
d = next(a for a in st.session_state.lista_precios if a["Modelo"] == mod_sel)
fmt = lambda x: f"{int(x):,}".replace(",", ".")

encabezado = "💎 *¡ATENCIÓN!* **Financiá el 70% de tu unidad y adjudicá con el 30% de su valor.**"
tp = "Plan 70/30"

if es_polo_o_tera(d["Modelo"]):
    adj_detalle = ADJ_POLO_TERA
    alic_30 = int(d["VM"] * 0.30)
    adelanto_12_cp = int(d["CPura"] * 12)
    adelanto_6_cp = int(d["CPura"] * 6)
    total_c2 = alic_30 + adelanto_12_cp
    total_c5 = alic_30 + adelanto_6_cp
    lineas_adj = (
        f"* Cuota 2 (30% = *${fmt(alic_30)}* + 12 cuotas puras = *${fmt(adelanto_12_cp)}*): *${fmt(total_c2)}*\n"
        f"* Cuota 5 (30% = *${fmt(alic_30)}* + 6 cuotas puras = *${fmt(adelanto_6_cp)}*): *${fmt(total_c5)}*\n"
        f"* Cuota 9 (solo 30%): *${fmt(alic_30)}*\n"
    )
else:
    adj_detalle = d.get("Adj") or ADJ_ASEGURADA_DEFAULT
    monto_c3_40 = int(d["VM"] * 0.40)
    monto_c8_30 = int(d["VM"] * 0.30)
    lineas_adj = (
        f"* Cuota 3 (40%): *${fmt(monto_c3_40)}*\n"
        f"* Cuota 8 (30%): *${fmt(monto_c8_30)}*\n"
    )

costo_normal = int(d["Susc"]) + int(d["C1"])
ahorro_total = costo_normal - int(d["Adh"])

pago_sin_adh = int(d["C1"])
ahorro_sin_adh = max(0, costo_normal - pago_sin_adh)

detalle_sin_adh = (
    f"ℹ️ *Si no adherís a débito automático:* la Cuota 1 y Suscripción con el descuento te quedan en *${fmt(pago_sin_adh)}*.\n"
    f"💰 *AHORRO:* ${fmt(ahorro_sin_adh)}"
)

cuerpo_base = (
    f"{encabezado}\n\n"
    f"Vigencia al **{st.session_state.fecha_vigencia}**:\n\n"
    f"🚘 **Vehículo:** **{d['Modelo']}**\n"
    f"* **Valor Unidad:** ${fmt(d['VM'])}\n"
    f"* **Tipo de Plan:** {tp}\n"
    f"🎈 *Adjudicación:* {adj_detalle}\n"
    f"{lineas_adj}"
    f"{TEXTO_USADO}\n\n"
)

cuerpo_restante = (
    f"\n\n**Inversión Inicial:**\n"
    f"* Suscripción: ${fmt(d['Susc'])}\n"
    f"* Cuota 1: ${fmt(d['C1'])}\n"
    f"* **Costo Normal:** ${fmt(costo_normal)} (ver beneficio exclusivo para obtener descuentos) 👇\n\n"
    f"🔥 *BENEFICIO EXCLUSIVO (adheriendo a débito automático de tarjeta de crédito):* Abonás solo *${fmt(d['Adh'])}*, cubriendo el INGRESO COMPLETO DE CUOTA 1 Y SUSCRIPCIÓN!\n"
    f"💰 *AHORRO:* ${fmt(ahorro_total)}\n\n"
    f"{detalle_sin_adh}\n\n"
    f"**Esquema de cuotas:**\n"
    f"* Cuotas 2 a 13: ${fmt(d['C2_13'])}\n"
    f"* Cuotas 14 a 84: ${fmt(d['CFin'])}\n\n"
    f"* Cuota Pura: ${fmt(d['CPura'])}\n"
    f"{ACLARACION_CUOTA_PURA}\n\n"
    f"{st.session_state.texto_cierre}"
)

msj = cuerpo_base + TEXTO_LICITACION_WA + cuerpo_restante
vista_previa_html = cuerpo_base + TEXTO_LICITACION_HTML + cuerpo_restante

st.subheader("👁️ Vista Previa del Presupuesto")
st.markdown(f'<div class="caja-previa">{vista_previa_html}</div>', unsafe_allow_html=True)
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
