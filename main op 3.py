import socket
import time
import requests
import random
import math
import json
from skyfield.api import load, EarthSatellite

#Estilos textos
BOLD = '\033[1m'
AZUL = '\033[34m'
CYAN = '\033[36m'
RESET = '\033[0m'


# --- CONFIGURACIÓN RED ---
ETHERNET_IP = ""
UDP_IP = "255.255.255.255"
UDP_PORT = 8888
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
#sock.bind((ETHERNET_IP), 0)
sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)

# --- DESCARGA AUTOMÁTICA DE ESA DISCOS ---
print(f"{BOLD}{AZUL}Descargando base de datos de basura espacial de ESA DISCOS...{RESET}")
# Nota: Regístrate en https://discosweb.esoc.esa.int/registration/ para obtener tu API key
# Reemplaza 'TU_API_KEY' con tu clave de API de ESA
api_key = 'ImQzOThkNTEzLWQwZTItNDcyNS1hZmUwLTQ0ZDI2MGI0NTA1YiI.beAIMk9NG7f_N97Zw2mC6mu9Dww'  # Tu API key de ESA DISCOS
url = "https://discosweb.esoc.esa.int/api/objects"
headers = {'Authorization': f'Bearer {api_key}', 'DiscosWeb-Api-Version': '2'}
try:
    response = requests.get(url, headers=headers, params={'sort': 'objectClass', 'page[size]': 100, 'include': 'states'})
    response.raise_for_status()
    data = response.json()
    print(f"Número de objetos obtenidos: {len(data['data'])}")
    tle_data = []
    state_dict = {inc['id']: inc for inc in data.get('included', []) if inc['type'] == 'state'}
    for obj in data['data']:
        name = obj['attributes']['name']
        print(f"Objeto: {name}, Clase: {obj['attributes'].get('objectClass')}")
        for state_ref in obj['relationships']['states']['data']:
            state_id = state_ref['id']
            state = state_dict.get(state_id)
            if state and 'tle' in state['attributes']:
                tle = state['attributes']['tle']
                tle_data.append(name)
                tle_data.append(tle['line1'])
                tle_data.append(tle['line2'])
                break  # Solo el primer TLE por objeto
except Exception as e:
    print(f"Descarga fallida: {e}")
    # Fallback a datos de ejemplo si falla
    tle_data = [
        "IRIDIUM 33",
        "1 24946U 97051C   26030.51596695  .00000398  00000+0  13280-3 0  9990",
        "2 24946  86.3831  47.7332 0009756  63.3308 296.8887 14.35076369485348",
        "IRIDIUM 33 DEB",
        "1 33773U 97051L   26030.52269874  .00001508  00000+0  44107-3 0  9991",
        "2 33773  86.3979  39.9031 0011139   4.4351 355.6946 14.43382100890511",
        "FENGYUN 1C DEB",
        "1 29501U 06046C   24001.00000000  .00000000  00000-0  00000-0 0  9999",
        "2 29501  98.0000  10.0000 0002000   0.0000  10.0000 15.48900000123456",
        "COSMOS 1408 DEB",
        "1 16612U 86018B   24001.00000000  .00000000  00000-0  00000-0 0  9999",
        "2 16612  82.0000  20.0000 0002000   0.0000  10.0000 15.48900000123457",
        "SL-8 DEB",
        "1 16613U 86018C   24001.00000000  .00000000  00000-0  00000-0 0  9999",
        "2 16613  82.0000  25.0000 0002000   0.0000  10.0000 15.48900000123458",
        "DELTA 1 DEB",
        "1 16614U 86018D   24001.00000000  .00000000  00000-0  00000-0 0  9999",
        "2 16614  82.0000  30.0000 0002000   0.0000  10.0000 15.48900000123459"
    ]

if not tle_data:
    print("No se obtuvieron TLEs de la API, usando datos de ejemplo.")
    tle_data = [
        "IRIDIUM 33",
        "1 24946U 97051C   26030.51596695  .00000398  00000+0  13280-3 0  9990",
        "2 24946  86.3831  47.7332 0009756  63.3308 296.8887 14.35076369485348",
        "IRIDIUM 33 DEB",
        "1 33773U 97051L   26030.52269874  .00001508  00000+0  44107-3 0  9991",
        "2 33773  86.3979  39.9031 0011139   4.4351 355.6946 14.43382100890511",
        "FENGYUN 1C DEB",
        "1 29501U 06046C   24001.00000000  .00000000  00000-0  00000-0 0  9999",
        "2 29501  98.0000  10.0000 0002000   0.0000  10.0000 15.48900000123456",
        "COSMOS 1408 DEB",
        "1 16612U 86018B   24001.00000000  .00000000  00000-0  00000-0 0  9999",
        "2 16612  82.0000  20.0000 0002000   0.0000  10.0000 15.48900000123457",
        "SL-8 DEB",
        "1 16613U 86018C   24001.00000000  .00000000  00000-0  00000-0 0  9999",
        "2 16613  82.0000  25.0000 0002000   0.0000  10.0000 15.48900000123458",
        "DELTA 1 DEB",
        "1 16614U 86018D   24001.00000000  .00000000  00000-0  00000-0 0  9999",
        "2 16614  82.0000  30.0000 0002000   0.0000  10.0000 15.48900000123459"
    ]

# Organizar TLEs en grupos de 3 líneas (Nombre, L1, L2)
it = iter(tle_data)
todos_los_objetos = []
for name in it:
    try:
        l1 = next(it)
        l2 = next(it)
        todos_los_objetos.append({'name': name.strip(), 'l1': l1, 'l2': l2})
    except StopIteration:
        break

# Función para calcular distancia entre dos satélites en un tiempo dado
def distancia_entre_sat(sat1, sat2, t):
    pos1 = sat1.at(t).position.km
    pos2 = sat2.at(t).position.km
    diff = pos1 - pos2
    return math.sqrt(diff[0]**2 + diff[1]**2 + diff[2]**2)

# Función simple para estimar probabilidad de colisión (simplificada)
# Basada en distancia: si < 1km, alta; <10km, media; etc.
def probabilidad_colision(dist):
    if dist < 1:
        return "Muy Alta"
    elif dist < 10:
        return "Alta"
    elif dist < 100:
        return "Media"
    else:
        return "Baja"

# Imprimir los TLEs obtenidos
print(f"{BOLD}{CYAN}TLEs obtenidos:{RESET}")
for obj in todos_los_objetos:
    print(f"Nombre: {obj['name']}")
    print(f"Línea 1: {obj['l1']}")
    print(f"Línea 2: {obj['l2']}")
    print()

# --- LÓGICA DE SELECCIÓN DE OBJETO ESPECÍFICO ---
ts = load.timescale()

# Encontrar el par de objetos más cercano
if len(todos_los_objetos) >= 2:
    min_dist = float('inf')
    min_pair = None
    now = ts.now()
    for i in range(len(todos_los_objetos)):
        for j in range(i + 1, len(todos_los_objetos)):
            sat1 = EarthSatellite(todos_los_objetos[i]['l1'], todos_los_objetos[i]['l2'], todos_los_objetos[i]['name'], ts)
            sat2 = EarthSatellite(todos_los_objetos[j]['l1'], todos_los_objetos[j]['l2'], todos_los_objetos[j]['name'], ts)
            dist = distancia_entre_sat(sat1, sat2, now)
            if dist < min_dist:
                min_dist = dist
                min_pair = (i, j)
    if min_pair:
        objeto_principal_data = todos_los_objetos[min_pair[0]]
        close_obj = todos_los_objetos[min_pair[1]]
        print(f"Par más cercano encontrado: {objeto_principal_data['name']} y {close_obj['name']}, Distancia: {min_dist:.2f} km")
    else:
        objeto_principal_data = todos_los_objetos[0]
        close_obj = todos_los_objetos[1] if len(todos_los_objetos) > 1 else None
else:
    objeto_principal_data = todos_los_objetos[0] if todos_los_objetos else None
    close_obj = None

if objeto_principal_data:
    objeto_principal = EarthSatellite(objeto_principal_data['l1'], objeto_principal_data['l2'], objeto_principal_data['name'], ts)
    print(f"{CYAN}Objeto principal seleccionado:{RESET}{BOLD} {objeto_principal_data['name']}{RESET}")
else:
    print("No hay objetos disponibles")
    exit()

# Calcular probabilidades con el objeto más cercano
print(f"{BOLD}{AZUL}Calculando probabilidades de colisión para {objeto_principal_data['name']}...{RESET}")
now = ts.now()
if close_obj:
    sat = EarthSatellite(close_obj['l1'], close_obj['l2'], close_obj['name'], ts)
    dist = distancia_entre_sat(objeto_principal, sat, now)
    prob = probabilidad_colision(dist)
    print(f"Con {close_obj['name']}: Distancia = {dist:.2f} km, Probabilidad = {prob}")
else:
    print("No hay otro objeto para comparar")

#print(todos_los_objetos)

# --- BUCLE DE TRANSMISIÓN ---
#while True:
#    t = ts.now()
#    for sat in grupo_cercano:
#        subpoint = sat.at(t).subpoint()
#        mensaje = f"{sat.name},{subpoint.latitude.degrees:.4f},{subpoint.longitude.degrees:.4f},{subpoint.elevation.km:.2f}"
#        sock.sendto(mensaje.encode(), (UDP_IP, UDP_PORT))
    
#    time.sleep(0.1)