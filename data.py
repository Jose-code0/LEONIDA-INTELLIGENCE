"""ETL: extracción HTTP, normalización y validación de vehículos."""
from datetime import datetime, timezone
import re
from urllib.parse import urljoin, urlparse
import pandas as pd
import requests

API_URL = 'https://gtatown.com/creators/data/vehicles.json'
SOURCE = 'https://gtatown.com/creators/data'


def fetch():
    response = requests.get(API_URL, timeout=(8, 25), headers={'Accept': 'application/json', 'User-Agent': 'LeonidaIntelligence/1.0 (educational dashboard)'})
    response.raise_for_status()
    return transform(response.json()), datetime.now(timezone.utc)


def key(value):
    return re.sub(r'[^a-z0-9]', '', str(value).lower())


def records(payload):
    # Admite arrays directos y envoltorios JSON habituales, sin asumir un único esquema.
    candidates = []
    def walk(node, depth=0):
        if depth > 5:
            return
        if isinstance(node, list):
            if node and all(isinstance(x, dict) for x in node):
                names = {key(k) for x in node[:20] for k in x}
                score = len(names & {'name','title','vehicle','vehiclename','model','displayname','class','vehicleclass','maker','manufacturer','brand','category','url'})
                if score:
                    candidates.append((score, len(node), node))
        elif isinstance(node, dict):
            for k, v in node.items():
                if key(k) not in {'licence','license','metadata','schema','columns','fields'}:
                    walk(v, depth+1)
    walk(payload)
    if not candidates:
        raise ValueError('El JSON no contiene una colección reconocible de vehículos. La API puede haber cambiado.')
    return max(candidates, key=lambda x: (x[0], x[1]))[2]


def text_value(value):
    if isinstance(value, dict):
        for k in ('name','title','label','en','value','slug'):
            if k in value:
                return text_value(value[k])
        return None
    if isinstance(value, (list, tuple)):
        return ', '.join(str(v) for v in value) if value else None
    if value is None or pd.isna(value):
        return None
    s = str(value).strip()
    return s if s and s.lower() not in {'null','none','nan','n/a','unknown','-'} else None


def get(row, *aliases):
    normalized = {key(k): v for k, v in row.items()}
    for alias in aliases:
        val = text_value(normalized.get(key(alias)))
        if val is not None:
            return val
    return None


def safe_url(value):
    if not value:
        return None
    url = urljoin('https://gtatown.com/', value)
    parsed = urlparse(url)
    return url if parsed.scheme == 'https' and parsed.hostname in {'gtatown.com','www.gtatown.com'} else None


def number(value):
    if value is None:
        return None
    try:
        n = float(re.sub(r'[$,\s]', '', value))
        return n if 0 <= n < float('inf') else None
    except (ValueError, TypeError):
        return None


def transform(payload):
    rows = records(payload)
    output = []
    for row in rows:
        # json_normalize permite campos anidados, además de los campos originales.
        flat = pd.json_normalize([row], sep='.').iloc[0].to_dict()
        raw = {**flat, **row}
        name = get(raw, 'name','vehicle_name','vehicle','title','displayName','model','vehicle.name','name.en')
        if not name:
            continue
        entry = {
            'Vehículo': name,
            'Clase': get(raw,'class','vehicleClass','vehicle_class','category','type','class.name','category.name') or 'Sin especificar',
            'Fabricante': get(raw,'maker','manufacturer','brand','make','manufacturer.name','maker.name','brand.name') or 'Sin especificar',
            'Precio': number(get(raw,'price','price.value','price.amount','cost','purchasePrice')),
            'Velocidad': number(get(raw,'speed','topSpeed','stats.speed','stat_speed','speed_stat','stats.topSpeed')),
            'Aceleración': number(get(raw,'acceleration','accel','stats.acceleration','stat_acceleration','stats.accel')),
            'Frenado': number(get(raw,'braking','brakes','stats.braking','stat_braking')),
            'Manejo': number(get(raw,'handling','stats.handling','stat_handling')),
            'Spoiler': (get(raw,'spoiler','isSpoiler','hasSpoiler','is_spoiler') or '').lower() in {'true','1','yes','sí'},
            'Data: GTA Town': safe_url(get(raw,'url','link','pageUrl','href','source_url')),
        }
        output.append(entry)
    if not output:
        raise ValueError('No se encontraron nombres de vehículos válidos en la respuesta.')
    df = pd.DataFrame(output).drop_duplicates(subset=['Vehículo','Clase','Fabricante']).reset_index(drop=True)
    for col in ['Precio','Velocidad','Aceleración','Frenado','Manejo']:
        df[col] = pd.to_numeric(df[col], errors='coerce')
    if (df['Clase'] == 'Sin especificar').all() or (df['Fabricante'] == 'Sin especificar').all():
        raise ValueError('No se reconocieron las clases o fabricantes. Revisa el esquema de la API antes de interpretar los gráficos.')
    return df, {'filas_json': len(rows), 'filas_validas':len(df), 'columnas_originales': sorted({str(k) for r in rows for k in r}), 'sin_clase':int(df['Clase'].eq('Sin especificar').sum()), 'sin_fabricante':int(df['Fabricante'].eq('Sin especificar').sum()), 'sin_enlace':int(df['Data: GTA Town'].isna().sum())}
