import socket
import time
import requests
import random
import math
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

# --- DESCARGA AUTOMÁTICA DE CELESTRAK ---
print(f"{BOLD}{AZUL}Descargando base de datos de basura espacial...{RESET}")
url = "https://celestrak.org/NORAD/elements/gp.php?GROUP=iridium&FORMAT=tle"
headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}
try:
    response = requests.get(url, headers=headers)
    tle_data = response.text.splitlines()
    if tle_data and '<!DOCTYPE' in tle_data[0]:
        raise Exception("Respuesta HTML")
except Exception as e:
    print("Descarga fallida, usando datos de ejemplo")
    tle_data = [
        "IRIDIUM 33 DEB",
        "1 25777U 99025A   24001.00000000  .00000000  00000-0  00000-0 0  9999",
        "2 25777  86.4000  10.0000 0002000   0.0000  10.0000 14.30000000    01",
        "IRIDIUM 33 DEB2",
        "1 25778U 99025B   24001.00000000  .00000000  00000-0  00000-0 0  9999",
        "2 25778  86.4000  10.0000 0002000   0.0000  10.0000 14.30000000    01",
        "IRIDIUM 33 DEB3",
        "1 25779U 99025C   24001.00000000  .00000000  00000-0  00000-0 0  9999",
        "2 25779  86.4000  10.0000 0002000   0.0000  10.0000 14.30000000    01"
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

# --- LÓGICA DE SELECCIÓN POR CERCANÍA ---
ts = load.timescale()

# Crear lista de satélites
sats = [EarthSatellite(obj['l1'], obj['l2'], obj['name'], ts) for obj in todos_los_objetos]

# Función para calcular distancia entre dos satélites en un tiempo dado
def distancia(sat1, sat2, t):
    pos1 = sat1.at(t).position.km
    pos2 = sat2.at(t).position.km
    return math.sqrt(sum((a - b) ** 2 for a, b in zip(pos1, pos2)))

# Calcular distancias mínimas para cada objeto
now = ts.now()
tiempos = [now + i * 3600 for i in range(25)]  # Cada hora por 24 horas
riesgos = {}
for i, sat in enumerate(sats):
    min_dist = float('inf')
    for j, other in enumerate(sats):
        if i != j:
            dist_min_t = min(distancia(sat, other, t) for t in tiempos)
            if dist_min_t < min_dist:
                min_dist = dist_min_t
    riesgos[sat.name] = min_dist

# Seleccionar el objeto con la menor distancia mínima (mayor riesgo)
if riesgos:
    objeto_riesgo = min(riesgos, key=riesgos.get)
    distancia_riesgo = riesgos[objeto_riesgo]
    # Calcular una probabilidad simple (mayor cuando distancia es menor)
    probabilidad = 1 / (distancia_riesgo + 1)  # Normalizada, entre 0 y 1
    print(f"{BOLD}{AZUL}Objeto con mayor probabilidad de colisión:{RESET} {objeto_riesgo}")
    print(f"Distancia mínima a otro objeto: {distancia_riesgo:.2f} km")
    print(f"Probabilidad estimada de colisión (basada en proximidad): {probabilidad:.4f}")

# --- BUCLE DE TRANSMISIÓN ---
#while True:
#    t = ts.now()
#    for sat in grupo_cercano:
#        subpoint = sat.at(t).subpoint()
#        mensaje = f"{sat.name},{subpoint.latitude.degrees:.4f},{subpoint.longitude.degrees:.4f},{subpoint.elevation.km:.2f}"
#        sock.sendto(mensaje.encode(), (UDP_IP, UDP_PORT))
    
#    time.sleep(0.1)

#print(todos_los_objetos)

# --- BUCLE DE TRANSMISIÓN ---
#while True:
#    t = ts.now()
#    for sat in grupo_cercano:
#        subpoint = sat.at(t).subpoint()
#        mensaje = f"{sat.name},{subpoint.latitude.degrees:.4f},{subpoint.longitude.degrees:.4f},{subpoint.elevation.km:.2f}"
#        sock.sendto(mensaje.encode(), (UDP_IP, UDP_PORT))
    
#    time.sleep(0.1)