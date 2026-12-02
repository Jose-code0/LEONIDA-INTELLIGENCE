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
        with st.expander('Radio Leonida · música ambiental opcional', expanded=False):
            st.audio(str(track), format='audio/mpeg' if track.suffix=='.mp3' else 'audio/wav', loop=True, autoplay=False)
            st.caption('Pulsa reproducir para activar el sonido. Puedes pausarlo o cambiar su volumen.')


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
    music()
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
    music()
    st.markdown(f'Datos: [GTA Town]({SOURCE}) · [API JSON]({API_URL}) · Proyecto académico no afiliado a Rockstar Games.')

if 'entered' not in st.session_state:
    st.session_state.entered=False
if st.session_state.entered:
    dashboard()
else:
    welcome()
