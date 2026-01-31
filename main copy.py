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
url = "https://celestrak.org/NORAD/elements/gp.php?GROUP=iridium-33-debris&FORMAT=tle"
try:
    response = requests.get(url)
    tle_data = response.text.splitlines()
except Exception as e:
    print("Descarga fallida")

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
last_update = time.time()

# 1. Elegimos un objeto "semilla" al azar
semilla_data = random.choice(todos_los_objetos)
semilla = EarthSatellite(semilla_data['l1'], semilla_data['l2'], semilla_data['name'], ts)
pos_semilla = semilla.at(ts.now()).position.km

print(f"{CYAN}Buscando objetos cerca de:{RESET}{BOLD} {semilla_data['name']}{RESET}")

# 2. Bucle principal con actualización cada minuto
while True:
    now = ts.now()
    
    # Actualizar datos cada 60 segundos
    if time.time() - last_update > 15:
        print(f"{BOLD}{AZUL}Actualizando base de datos de basura espacial...{RESET}")
        try:
            response = requests.get(url)
            tle_data = response.text.splitlines()
            it = iter(tle_data)
            todos_los_objetos = []
            for name in it:
                try:
                    l1 = next(it)
                    l2 = next(it)
                    todos_los_objetos.append({'name': name.strip(), 'l1': l1, 'l2': l2})
                except StopIteration:
                    break
            # Re-elegir semilla
            semilla_data = random.choice(todos_los_objetos)
            semilla = EarthSatellite(semilla_data['l1'], semilla_data['l2'], semilla_data['name'], ts)
            pos_semilla = semilla.at(now).position.km
            print(f"{CYAN}Nueva semilla:{RESET}{BOLD} {semilla_data['name']}{RESET}")
            last_update = time.time()
        except Exception as e:
            print(f"Error al actualizar datos: {e}")
    
    for obj in todos_los_objetos:
        sat = EarthSatellite(obj['l1'], obj['l2'], obj['name'], ts)
        subpoint = sat.at(now).subpoint()
        velocity = sat.at(now).velocity.km_per_s
        print(f"{BOLD}{obj['name']}:{RESET} lat {subpoint.latitude.degrees:.4f}, lon {subpoint.longitude.degrees:.4f}, alt {subpoint.elevation.km:.2f}, vel_x: {velocity[0]:.2f} vel_y: {velocity[1]:.2f} vel_z: {velocity[2]:.2f} km/s")
        time.sleep(0.2)

#print(todos_los_objetos)

# --- BUCLE DE TRANSMISIÓN ---
#while True:
#    t = ts.now()
#    for sat in grupo_cercano:
#        subpoint = sat.at(t).subpoint()
#        mensaje = f"{sat.name},{subpoint.latitude.degrees:.4f},{subpoint.longitude.degrees:.4f},{subpoint.elevation.km:.2f}"
#        sock.sendto(mensaje.encode(), (UDP_IP, UDP_PORT))
    
#    time.sleep(0.1)