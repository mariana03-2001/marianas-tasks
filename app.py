import streamlit as st
from datetime import date, datetime
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))
from tareas import cargar_tareas, guardar_tareas

# ── Configuración de página ──────────────────────────────────────────────────

st.set_page_config(
    page_title="Mariana's Tasks",
    page_icon="🌸",
    layout="centered",
)

# ── Session state: valores por defecto ───────────────────────────────────────
# Cambio 1: rastrea qué tarea está en modo edición (None = ninguna)
# Cambio 4: rastrea si el modo oscuro está activo
if "editando"       not in st.session_state: st.session_state.editando       = None
if "dark_mode"      not in st.session_state: st.session_state.dark_mode      = False
if "categoria_activa" not in st.session_state: st.session_state.categoria_activa = "All"

# ── CSS dinámico (Cambio 4: dos paletas) ─────────────────────────────────────

PASTEL = """
  .stApp                { background-color: #faf8f5; }
  .card                 { background: #ffffff; color: #3a3a3a;
                          box-shadow: 0 2px 10px rgba(0,0,0,0.05); }
  .card-titulo          { color: #3a3a3a; }
  .card-meta            { color: #999; }
  .card-id              { color: #cccccc; }
  .card.hecha           { background: #f7f7f7; }
  .card.vencida         { background: #fff5f3; }
  .edit-form            { background: #f9f4f0; border-radius: 12px; padding: 14px; margin-bottom: 12px; }
  section[data-testid="stSidebar"] { background-color: #fff8f6; }
"""

DARK = """
  .stApp                { background-color: #12121f; }
  .card                 { background: #1e1e30; color: #dde1f0;
                          box-shadow: 0 2px 10px rgba(0,0,0,0.35); }
  .card-titulo          { color: #dde1f0; }
  .card-meta            { color: #7a7f9a; }
  .card-id              { color: #4a4f6a; }
  .card.hecha           { background: #181828; opacity: 0.65; }
  .card.vencida         { background: #2a1a1a; }
  .edit-form            { background: #252540; border-radius: 12px; padding: 14px; margin-bottom: 12px; }
  section[data-testid="stSidebar"] { background-color: #0f0f20; }
"""

paleta = DARK if st.session_state.dark_mode else PASTEL

st.markdown(f"""
<style>
  /* ── Base compartida ── */
  .card {{
    border-radius: 14px;
    padding: 16px 20px;
    margin-bottom: 4px;
    border-left: 6px solid #e0dbd5;
  }}
  .card.alta    {{ border-left-color: #f5a7b8; }}
  .card.media   {{ border-left-color: #f9d79e; }}
  .card.baja    {{ border-left-color: #a8dfc9; }}
  .card.vencida {{ border-left-color: #f0a090; }}
  .card.hecha   {{ border-left-color: #d5d5d5; }}

  .card-titulo {{
    font-size: 1.05rem; font-weight: 600;
    margin: 0 0 5px 0; word-break: break-word;
  }}
  .card.hecha .card-titulo {{ text-decoration: line-through; color: #aaaaaa; }}
  .card-meta {{
    font-size: 0.8rem; display: flex;
    gap: 10px; flex-wrap: wrap; align-items: center;
  }}
  .badge {{
    display: inline-block; padding: 2px 9px; border-radius: 99px;
    font-size: 0.7rem; font-weight: 700;
    text-transform: uppercase; letter-spacing: 0.05em;
  }}
  .badge.alta  {{ background: #fde8ee; color: #c0607a; }}
  .badge.media {{ background: #fef6e0; color: #b8860b; }}
  .badge.baja  {{ background: #e4f6ee; color: #3a9e7a; }}
  .vencida-tag {{ color: #d9604a; font-weight: 700; font-size: 0.78rem; }}
  .card-id     {{ font-size: 0.7rem; margin-top: 3px; }}

  /* ── Paleta activa ── */
  {paleta}
</style>
""", unsafe_allow_html=True)

# ── Sidebar ───────────────────────────────────────────────────────────────────

with st.sidebar:
    # Cambio 4: toggle modo oscuro en la parte superior del sidebar
    modo_label = "☀️ Modo claro" if st.session_state.dark_mode else "🌙 Modo oscuro"
    if st.button(modo_label, use_container_width=True):
        st.session_state.dark_mode = not st.session_state.dark_mode
        st.rerun()

    st.title("🌸 Mariana's Tasks")
    st.divider()
    st.subheader("Nueva tarea")

    with st.form("form_agregar", clear_on_submit=True):
        descripcion = st.text_input("Descripción", placeholder="Ej: Comprar leche")
        categoria   = st.selectbox("Categoría", ["Personal", "Work"], index=0)
        prioridad   = st.selectbox("Prioridad", ["alta", "media", "baja"], index=1)
        fecha       = st.date_input("Fecha límite (opcional)", value=None, min_value=date.today())
        submitted   = st.form_submit_button("Agregar tarea", use_container_width=True)

    if submitted:
        if not descripcion.strip():
            st.error("Escribe una descripción.")
        else:
            tareas_todas = cargar_tareas()
            nueva = {
                "id":          (tareas_todas[-1]["id"] + 1) if tareas_todas else 1,
                "descripcion": descripcion.strip(),
                "completada":  False,
                "fecha_limite": fecha.isoformat() if fecha else None,
                "prioridad":   prioridad,
                "categoria":   categoria,
            }
            tareas_todas.append(nueva)
            guardar_tareas(tareas_todas)
            st.success(f"Tarea #{nueva['id']} agregada.")
            st.rerun()

# ── Cuerpo principal ──────────────────────────────────────────────────────────

st.header("Mariana's Tasks ✨")

todas = cargar_tareas()

if not todas:
    st.info("No hay tareas todavía. Agrega una desde el panel izquierdo.")
    st.stop()

# ── Cambio 2: contadores por categoría ───────────────────────────────────────
# Pendientes = no completadas. Las tareas sin campo "categoria" cuentan como Personal.

def pendientes_en(lista, cat):
    return sum(1 for t in lista if not t["completada"] and t.get("categoria", "Personal") == cat)

cnt_all      = sum(1 for t in todas if not t["completada"])
cnt_personal = pendientes_en(todas, "Personal")
cnt_work     = pendientes_en(todas, "Work")

# ── Botones de categoría con contadores ──────────────────────────────────────

col_all, col_personal, col_work = st.columns(3)

with col_all:
    if st.button(f"🗂 All ({cnt_all})", use_container_width=True,
                 type="primary" if st.session_state.categoria_activa == "All" else "secondary"):
        st.session_state.categoria_activa = "All"
        st.rerun()

with col_personal:
    if st.button(f"🏠 Personal ({cnt_personal})", use_container_width=True,
                 type="primary" if st.session_state.categoria_activa == "Personal" else "secondary"):
        st.session_state.categoria_activa = "Personal"
        st.rerun()

with col_work:
    if st.button(f"💼 Work ({cnt_work})", use_container_width=True,
                 type="primary" if st.session_state.categoria_activa == "Work" else "secondary"):
        st.session_state.categoria_activa = "Work"
        st.rerun()

st.markdown("<div style='margin-top:8px'></div>", unsafe_allow_html=True)

# Filtrar por categoría
cat = st.session_state.categoria_activa
tareas = todas if cat == "All" else [t for t in todas if t.get("categoria", "Personal") == cat]

# ── Filtro de estado + Cambio 3: ordenamiento ────────────────────────────────

col_filtro, col_orden = st.columns([1, 1])

with col_filtro:
    filtro = st.radio(
        "Mostrar:",
        ["Todas", "Pendientes", "Completadas"],
        horizontal=True,
        label_visibility="collapsed",
    )

with col_orden:
    orden = st.selectbox(
        "Ordenar por",
        ["Fecha límite", "Prioridad", "Estado"],
        label_visibility="collapsed",
    )

hoy = date.today()

if filtro == "Pendientes":
    tareas_filtradas = [t for t in tareas if not t["completada"]]
elif filtro == "Completadas":
    tareas_filtradas = [t for t in tareas if t["completada"]]
else:
    tareas_filtradas = list(tareas)

# Cambio 3: aplicar orden
PRIORIDAD_ORDEN = {"alta": 0, "media": 1, "baja": 2}

if orden == "Fecha límite":
    # Tareas sin fecha van al final usando una fecha muy lejana como sustituto
    tareas_filtradas.sort(key=lambda t: t.get("fecha_limite") or "9999-12-31")
elif orden == "Prioridad":
    tareas_filtradas.sort(key=lambda t: PRIORIDAD_ORDEN.get(t.get("prioridad", "media"), 1))
elif orden == "Estado":
    # Pendientes primero (completada=False → 0, True → 1)
    tareas_filtradas.sort(key=lambda t: int(t["completada"]))

if not tareas_filtradas:
    st.info("No hay tareas en esta categoría.")
    st.stop()

# ── Renderizar tarjetas ───────────────────────────────────────────────────────

for t in tareas_filtradas:
    completada  = t["completada"]
    prioridad_t = t.get("prioridad", "media")
    fecha_lim   = t.get("fecha_limite")

    vencida = (
        not completada
        and fecha_lim is not None
        and date.fromisoformat(fecha_lim) < hoy
    )

    clase_card = "hecha" if completada else ("vencida" if vencida else prioridad_t)

    meta_partes = [f'<span class="badge {prioridad_t}">{prioridad_t}</span>']
    if fecha_lim:
        fecha_fmt = datetime.strptime(fecha_lim, "%Y-%m-%d").strftime("%d/%m/%Y")
        meta_partes.append(f"📅 {fecha_fmt}")
    if vencida:
        meta_partes.append('<span class="vencida-tag">⚠ vencida</span>')

    st.markdown(f"""
    <div class="card {clase_card}">
      <p class="card-titulo">{t['descripcion']}</p>
      <div class="card-meta">{''.join(meta_partes)}</div>
      <div class="card-id">#{t['id']} · {t.get('categoria', 'Personal')}</div>
    </div>
    """, unsafe_allow_html=True)

    # ── Cambio 1: formulario de edición inline ────────────────────────────────
    # Si esta tarea está siendo editada, mostramos el formulario debajo de la tarjeta

    if st.session_state.editando == t["id"]:
        with st.container():
            st.markdown('<div class="edit-form">', unsafe_allow_html=True)
            with st.form(key=f"form_editar_{t['id']}"):
                nueva_desc  = st.text_input("Descripción", value=t["descripcion"])
                nueva_prio  = st.selectbox(
                    "Prioridad", ["alta", "media", "baja"],
                    index=["alta", "media", "baja"].index(t.get("prioridad", "media"))
                )
                fecha_actual = (
                    date.fromisoformat(t["fecha_limite"]) if t.get("fecha_limite") else None
                )
                nueva_fecha = st.date_input("Fecha límite (opcional)", value=fecha_actual)
                col_g, col_c = st.columns(2)
                with col_g:
                    guardar = st.form_submit_button("💾 Guardar", use_container_width=True)
                with col_c:
                    cancelar = st.form_submit_button("✕ Cancelar", use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)

        if guardar:
            if not nueva_desc.strip():
                st.error("La descripción no puede estar vacía.")
            else:
                for tarea in todas:
                    if tarea["id"] == t["id"]:
                        tarea["descripcion"] = nueva_desc.strip()
                        tarea["prioridad"]   = nueva_prio
                        tarea["fecha_limite"] = nueva_fecha.isoformat() if nueva_fecha else None
                guardar_tareas(todas)
                st.session_state.editando = None
                st.rerun()

        if cancelar:
            st.session_state.editando = None
            st.rerun()

    # ── Botones de acción ─────────────────────────────────────────────────────

    if not completada:
        col1, col2, col3 = st.columns(3)
        with col1:
            # Cambio 5: confeti al completar
            if st.button("✓ Completar", key=f"completar_{t['id']}", use_container_width=True):
                for tarea in todas:
                    if tarea["id"] == t["id"]:
                        tarea["completada"] = True
                guardar_tareas(todas)
                st.balloons()   # 🎉 animación de celebración
                st.rerun()
        with col2:
            if st.button("✏️ Editar", key=f"editar_{t['id']}", use_container_width=True):
                st.session_state.editando = (
                    None if st.session_state.editando == t["id"] else t["id"]
                )
                st.rerun()
        with col3:
            if st.button("🗑 Eliminar", key=f"eliminar_{t['id']}", use_container_width=True):
                todas = [tarea for tarea in todas if tarea["id"] != t["id"]]
                guardar_tareas(todas)
                st.rerun()
    else:
        col1, col2 = st.columns([1, 1])
        with col1:
            if st.button("✏️ Editar", key=f"editar_{t['id']}", use_container_width=True):
                st.session_state.editando = (
                    None if st.session_state.editando == t["id"] else t["id"]
                )
                st.rerun()
        with col2:
            if st.button("🗑 Eliminar", key=f"eliminar_{t['id']}", use_container_width=True):
                todas = [tarea for tarea in todas if tarea["id"] != t["id"]]
                guardar_tareas(todas)
                st.rerun()

    st.markdown("<div style='margin-bottom:6px'></div>", unsafe_allow_html=True)
