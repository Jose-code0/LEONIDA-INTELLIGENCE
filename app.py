"""LEONIDA INTELLIGENCE: dashboard de una página en Streamlit."""
from pathlib import Path
from datetime import timezone, timedelta
import base64
import html
import random
import pandas as pd
import plotly.express as px
import requests
import streamlit as st
from data import fetch, API_URL, SOURCE

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / 'assets'
st.set_page_config(page_title='Leonida Intelligence | GTA VI', page_icon='🌴', layout='wide')
st.markdown((ASSETS/'style.css').read_text(encoding='utf-8'), unsafe_allow_html=True)


# Cinematic Update 2.0: trusted local CSS and JS, no external assets.
CINEMATIC_CSS = r'''
<style>
/* CINEMATIC UPDATE — local styles; no network dependencies. */
.hero,.dash-head {animation:li-enter .65s cubic-bezier(.2,.75,.25,1) both;}
@keyframes li-enter {from{opacity:0;transform:translateY(9px)}to{opacity:1;transform:translateY(0)}}
.hero:after {content:"";position:absolute;inset:0;pointer-events:none;z-index:-1;background:linear-gradient(120deg,transparent 28%,#ffd4ef13 48%,transparent 66%);background-size:240% 100%;animation:li-sweep 13s ease-in-out infinite;}
@keyframes li-sweep {0%,100%{background-position:100% 0}50%{background-position:0% 0}}
.hero .accent {text-shadow:0 0 26px #ff84c24a;}
.particles i:nth-child(3n){background:#ffd3a4;box-shadow:0 0 12px #ffac82;}
.particles i:nth-child(5n){background:#bda5ff;box-shadow:0 0 12px #a68cff;}
[data-testid="stMetric"] {background:linear-gradient(145deg,#30223cdd,#171629eb);border-color:#9b6a944d;box-shadow:0 8px 24px #09061340;transition:transform .22s ease,border-color .22s ease,box-shadow .22s ease;}
[data-testid="stMetric"]:hover {transform:translateY(-3px);border-color:#f0a4cc99;box-shadow:0 10px 30px #e982ba16;}
[data-testid="stMetricValue"] {text-shadow:0 0 14px #ff8ec133;}
.stButton button {transition:transform .2s ease,box-shadow .2s ease,filter .2s ease;}
.stButton button:hover {transform:translateY(-2px);box-shadow:0 5px 22px #ed8cc43d;filter:brightness(1.09);}
.stButton button:active {transform:translateY(0) scale(.98);}
.stButton button:focus-visible {outline:2px solid #ffc6e4;outline-offset:3px;}
[data-testid="stPlotlyChart"] {border:1px solid #7f587b38;border-radius:14px;padding:6px;transition:border-color .25s ease;}
[data-testid="stPlotlyChart"]:hover {border-color:#d69ac27a;}
.insight {box-shadow:0 0 18px #f98fb910;}
.li-radio {display:inline-flex;align-items:center;gap:5px;letter-spacing:.05em;font-weight:750;color:#ffc3df;}
.li-radio-mark {display:inline-block;width:7px;height:7px;margin-right:5px;border-radius:50%;background:#ff9acb;box-shadow:0 0 9px #ff9acb;animation:li-pulse 2.8s ease-in-out infinite;}
@keyframes li-pulse {0%,100%{opacity:.55}50%{opacity:1}}
#li-pointer-layer {position:fixed;inset:0;z-index:999999;pointer-events:none;overflow:hidden;}
#li-pointer-glow {position:absolute;left:0;top:0;width:124px;height:124px;border-radius:50%;background:radial-gradient(circle,#ffaad32b 0%,#f184c114 32%,transparent 70%);opacity:0;transition:opacity .2s ease;will-change:transform;pointer-events:none;}
.li-pointer-spark {position:absolute;width:3px;height:3px;border-radius:50%;background:#ffcee6;box-shadow:0 0 7px #ff9bc8;pointer-events:none;}
@media (hover:hover) and (pointer:fine) and (prefers-reduced-motion:no-preference) {
  .stApp {cursor:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='24' height='24' viewBox='0 0 24 24'%3E%3Cpath d='M3 2L4 19L9 14L13 21L16 19L12 12L19 11Z' fill='%23fff0f8' stroke='%23b94f8c' stroke-width='1.3' stroke-linejoin='round'/%3E%3C/svg%3E") 3 2,auto;}
  .stApp button:not(:disabled), .stApp a {cursor:pointer;}
  .stApp input, .stApp textarea {cursor:text;}
}
@media (prefers-reduced-motion:reduce), (pointer:coarse) {
 #li-pointer-layer{display:none!important;}
}
@media (prefers-reduced-motion:reduce) {
 .hero,.dash-head,.hero:after,.li-radio-mark{animation:none!important;}
 [data-testid="stMetric"],.stButton button,[data-testid="stPlotlyChart"]{transition:none!important;}
 [data-testid="stMetric"]:hover,.stButton button:hover{transform:none!important;}
}
</style>
'''
CINEMATIC_JS = r'''
(function (win) {
  'use strict';
  const doc = win.document;
  if (win.__leonidaCinematicV2) return;
  win.__leonidaCinematicV2 = true;
  const allowed = win.matchMedia('(hover: hover) and (pointer: fine) and (prefers-reduced-motion: no-preference)');
  let layer, glow, raf = 0, x = 0, y = 0, lastSpark = 0, lastX = -100, lastY = -100;
  const sparks = new Set();
  function mount() {
    if (layer && layer.isConnected) return;
    layer = doc.createElement('div'); layer.id = 'li-pointer-layer'; layer.setAttribute('aria-hidden', 'true');
    glow = doc.createElement('div'); glow.id = 'li-pointer-glow';
    layer.appendChild(glow); doc.body.appendChild(layer);
  }
  function hide() { if (glow) glow.style.opacity = '0'; }
  function draw() {
    raf = 0;
    if (!allowed.matches || doc.hidden) { hide(); return; }
    mount();
    glow.style.transform = 'translate3d(' + (x-62) + 'px,' + (y-62) + 'px,0)';
    glow.style.opacity = '1';
    const now = win.performance.now();
    if (now-lastSpark < 65 || Math.hypot(x-lastX,y-lastY) < 16 || sparks.size >= 8) return;
    lastSpark = now; lastX = x; lastY = y;
    const spark = doc.createElement('i'); spark.className = 'li-pointer-spark';
    spark.style.left = x + 'px'; spark.style.top = y + 'px';
    layer.appendChild(spark); sparks.add(spark);
    const remove = () => { spark.remove(); sparks.delete(spark); };
    if (!spark.animate) { remove(); return; }
    const anim = spark.animate([{opacity:.65,transform:'translate(0,0) scale(1)'},{opacity:0,transform:'translate(-5px,8px) scale(.3)'}],{duration:420,easing:'ease-out'});
    anim.onfinish = remove; anim.oncancel = remove;
  }
  doc.addEventListener('pointermove', function(e) {
    if (!allowed.matches || e.pointerType === 'touch' || doc.hidden) return;
    x = e.clientX; y = e.clientY;
    if (!raf) raf = win.requestAnimationFrame(draw);
  }, {passive:true});
  doc.addEventListener('pointerout', e => {if (!e.relatedTarget) hide();}, {passive:true});
  win.addEventListener('blur', hide);
  doc.addEventListener('visibilitychange', () => {if (doc.hidden) hide();});
  if (allowed.addEventListener) allowed.addEventListener('change', hide);
})(window);
'''

def cinematic_effects():
    st.markdown(CINEMATIC_CSS, unsafe_allow_html=True)
    import inspect
    if 'unsafe_allow_javascript' in inspect.signature(st.html).parameters:
        st.html('<script>' + CINEMATIC_JS + '</script>', unsafe_allow_javascript=True)
    else:
        from streamlit.components.v1 import html as component_html
        fallback = CINEMATIC_JS.replace('})(window);', '})(window.parent);')
        component_html('<script>try {' + fallback + '} catch (e) { /* CSS effects remain active */ }</script>', height=0, scrolling=False)

@st.cache_data(show_spinner=False)
def image_uri():
    return 'data:image/webp;base64,' + base64.b64encode((ASSETS/'vice-city.webp').read_bytes()).decode('ascii')

@st.cache_data(ttl=300, show_spinner=False)
def load_data():
    # EXTRACT + TRANSFORM + LOAD: HTTP, DataFrame validado y carga en memoria/caché.
    return fetch()


def music():
    track = ASSETS/'musica.mp3'
    if not track.exists():
        track = ASSETS/'ambiente.wav'
    if track.exists():
        # Mantener el reproductor en la misma posición del árbol de Streamlit
        # en todas las vistas y reruns, sin recrearlo dentro de cada pantalla.
        label, player = st.columns([1, 2], vertical_alignment='center')
        with label:
            st.markdown('<span class="li-radio"><span class="li-radio-mark" aria-hidden="true"></span>RADIO LEONIDA · FM</span>', unsafe_allow_html=True)
            st.caption('Sonido ambiental · pulsa el altavoz para silenciar')
        with player:
            st.audio(str(track), format='audio/mpeg' if track.suffix=='.mp3' else 'audio/wav', loop=True, autoplay=True)


def welcome():
    rng = random.Random(6)
    dots = ''.join(f'<i style="left:{rng.randrange(1,99)}%;width:{s}px;height:{s}px;animation-duration:{rng.uniform(7,16):.2f}s;animation-delay:-{rng.uniform(0,16):.2f}s"></i>' for s in (rng.choice([2,2,3,4]) for _ in range(42)))
    st.markdown(f'''<section class="hero" style="background-image:url('{image_uri()}')"><div class="particles" aria-hidden="true">{dots}</div><div><div class="eyebrow">Vice City // Data Division · 01</div><h1>LEONIDA<br><span class="accent">INTELLIGENCE.</span></h1><p>Explora el catálogo de vehículos de Grand Theft Auto VI mediante datos reales de una API pública.</p></div></section>''',unsafe_allow_html=True)
    a,b = st.columns([2,1])
    with a:
        st.caption('EXTRACT / TRANSFORM / LOAD / PRESENT  ·  Proyecto académico BIS08')
    with b:
        if st.button('EXPLORAR DASHBOARD  →',type='primary',use_container_width=True):
            st.session_state.entered=True
            st.rerun()
    st.caption('Proyecto educativo no oficial. Imagen de portada aportada por el usuario. Fuente de datos: GTA Town.')


def format_chart(fig):
    fig.update_layout(paper_bgcolor='rgba(0,0,0,0)',plot_bgcolor='rgba(0,0,0,0)',font_color='#f6e8f2',margin=dict(l=5,r=12,t=15,b=15),height=370,showlegend=False)
    fig.update_xaxes(gridcolor='#342940',zeroline=False)
    fig.update_yaxes(gridcolor='#342940',zeroline=False)
    return fig


def frequency_chart(df,col,color):
    counts=df[col].value_counts().rename_axis(col).reset_index(name='Cantidad')
    counts=counts.head(12).sort_values('Cantidad',ascending=True)
    fig=px.bar(counts,x='Cantidad',y=col,orientation='h',text='Cantidad',color_discrete_sequence=[color])
    fig.update_traces(textposition='auto',hovertemplate='%{y}<br>Vehículos: %{x}<extra></extra>')
    fig.update_yaxes(title=None)
    return format_chart(fig)


def dashboard():
    st.markdown(f'''<section class="dash-head" style="background-image:linear-gradient(90deg,#120d22f7,#20102f99,#1b112855),url('{image_uri()}')"><div class="eyebrow">Leonida Intelligence / Garage Analytics</div><h1>El garaje de Vice City</h1><p>Analiza la distribución de vehículos, clases y fabricantes del catálogo comunitario de GTA VI.</p></section>''',unsafe_allow_html=True)
    a,b,c = st.columns([1,1,2])
    with a:
        if st.button('← Inicio',use_container_width=True):
            st.session_state.entered=False
            st.rerun()
    with b:
        refresh=st.button('↻ Actualizar datos',use_container_width=True)
    if refresh:
        load_data.clear()
    try:
        with st.spinner('Estableciendo conexión con GTA Town…'):
            (df,report),timestamp=load_data()
    except (requests.RequestException,ValueError,TypeError,KeyError) as exc:
        st.error('No se pudo cargar o validar la API. Comprueba tu conexión y vuelve a pulsar Actualizar datos. No se mostrarán datos inventados.')
        st.caption(f'Detalle técnico: {exc}')
        st.link_button('Abrir endpoint JSON',API_URL)
        return
    local_time=timestamp.astimezone(timezone(timedelta(hours=-6)))
    with c:
        st.caption(f'● API consultada · {local_time:%d/%m/%Y %H:%M:%S} (Costa Rica) · caché 5 min')
    st.subheader('Explora el catálogo')
    st.caption('Todos los indicadores, gráficos y la tabla se actualizan con la selección. Se muestran los 12 grupos más frecuentes en cada gráfico.')
    reveal = st.checkbox('Mostrar registros marcados como spoilers',value=False)
    available = df if reveal else df.loc[~df['Spoiler']]
    f1,f2,f3=st.columns(3)
    with f1:
        classes=st.multiselect('Clases de vehículo',sorted(available['Clase'].unique()),placeholder='Todas las clases')
    with f2:
        makers=st.multiselect('Fabricantes',sorted(available['Fabricante'].unique()),placeholder='Todos los fabricantes')
    with f3:
        search=st.text_input('Buscar vehículo',placeholder='Nombre del vehículo…')
    filtered=available.copy()
    if classes: filtered=filtered.loc[filtered['Clase'].isin(classes)]
    if makers: filtered=filtered.loc[filtered['Fabricante'].isin(makers)]
    if search.strip(): filtered=filtered.loc[filtered['Vehículo'].str.contains(search.strip(),case=False,regex=False,na=False)]
    m1,m2,m3,m4=st.columns(4)
    m1.metric('Vehículos',f'{len(filtered):,}')
    m2.metric('Clases conocidas',filtered.loc[filtered.Clase.ne('Sin especificar'),'Clase'].nunique())
    m3.metric('Fabricantes conocidos',filtered.loc[filtered.Fabricante.ne('Sin especificar'),'Fabricante'].nunique())
    m4.metric('Del catálogo visible',f'{100*len(filtered)/len(available):.1f}%' if len(available) else '0%')
    if filtered.empty:
        st.info('No hay vehículos que coincidan con los filtros. Cambia la selección.')
    else:
        g1,g2=st.columns(2)
        with g1:
            st.subheader('Vehículos por clase')
            st.plotly_chart(frequency_chart(filtered,'Clase','#f28bb9'),use_container_width=True)
        with g2:
            st.subheader('Vehículos por fabricante')
            st.plotly_chart(frequency_chart(filtered,'Fabricante','#a99af5'),use_container_width=True)
        st.subheader('Registros detallados')
        cols=['Vehículo','Clase','Fabricante']+[c for c in ['Precio','Velocidad','Aceleración','Frenado','Manejo'] if filtered[c].notna().any()]+['Data: GTA Town']
        table=filtered[cols].sort_values('Vehículo')
        st.dataframe(table,hide_index=True,use_container_width=True,height=340,column_config={'Data: GTA Town':st.column_config.LinkColumn('Data: GTA Town',display_text='Ver ficha ↗'),'Precio':st.column_config.NumberColumn('Precio en el juego',format='$%d')})
        st.caption('Las estadísticas numéricas, cuando existen, se reproducen tal como las proporciona la API; no son mediciones independientes. Los valores desconocidos se conservan sin inventar datos.')
        st.subheader('Conclusión del análisis')
        def top(col):
            counts=filtered.loc[filtered[col].ne('Sin especificar'),col].value_counts()
            if counts.empty: return 'No hay datos conocidos suficientes sobre '+col.lower()+'.'
            n=int(counts.iloc[0]); names=', '.join(map(str,counts[counts.eq(n)].index))
            return f'{"La clase" if col=="Clase" else "El fabricante"} con mayor representación: {names} ({n} de {len(filtered)} vehículos; {n/len(filtered):.1%} de la selección).'
        conclusion=f'En los {len(filtered)} vehículos seleccionados, {top("Clase")} {top("Fabricante")} Estos resultados describen el catálogo consultado, no necesariamente todos los vehículos del juego.'
        st.markdown(f'<div class="insight">{html.escape(conclusion)}</div>',unsafe_allow_html=True)
    with st.expander('Calidad de datos y proceso ETLP'):
        st.write(f"Filas recibidas: {report['filas_json']} · Filas válidas: {report['filas_validas']} · Sin clase: {report['sin_clase']} · Sin fabricante: {report['sin_fabricante']} · Sin enlace de fuente: {report['sin_enlace']}")
        st.write('Columnas originales de la API:',report['columnas_originales'])
        st.write('Extract: GET con timeout. Transform: normalización JSON a DataFrame, validación y eliminación de duplicados. Load: DataFrame en memoria y caché. Present: filtros, indicadores, visualizaciones, tabla y conclusión.')
        st.write('API pública:',API_URL)
    st.markdown(f'Datos: [GTA Town]({SOURCE}) · [API JSON]({API_URL}) · Proyecto académico no afiliado a Rockstar Games.')

# Un único reproductor compartido por la portada y el dashboard.
music()
cinematic_effects()

if 'entered' not in st.session_state:
    st.session_state.entered=False
if st.session_state.entered:
    dashboard()
else:
    welcome()
