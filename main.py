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
VERDE = '\033[32m'
AMARILLO = '\033[33m'
ROJO = '\033[31m'

ciclo = True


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
        ciclo = False
        return "Muy Alta"
    elif dist < 50:
        ciclo = False
        return f"Alta"
    elif dist < 185:
        return f"{AMARILLO}Media \n Avisando a personal en tierra{RESET}"
    else:
        return f"{VERDE}Baja{RESET}"

# --- LÓGICA DE SELECCIÓN POR CERCANÍA ---
ts = load.timescale()
last_update = time.time()

# 1. Elegimos un objeto "semilla" al azar
semilla_data = random.choice(todos_los_objetos)
semilla = EarthSatellite(semilla_data['l1'], semilla_data['l2'], semilla_data['name'], ts)
pos_semilla = semilla.at(ts.now()).position.km

print(f"{CYAN}Buscando objetos cerca de:{RESET}{BOLD} {semilla_data['name']}{RESET}")

# 2. Bucle principal con actualización cada minuto
while ciclo:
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
    
    # Encontrar el par de objetos más cercano
    if len(todos_los_objetos) >= 2:
        min_dist = float('inf')
        min_pair = None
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
            # Calcular probabilidades de colisión
            prob = probabilidad_colision(min_dist)
            print(f"Probabilidad de colisión: {prob}")
            if prob == "Alta":
                print(f"{ROJO}{BOLD}¡Alerta!{ROJO} INICIANDO MANIOBRAS EVASIVAS. Deteniendo el ciclo.{RESET}")
                break
        else:
            print("No se encontró un par cercano")
    else:
        print("No hay suficientes objetos para comparar")
    
    #time.sleep(0)