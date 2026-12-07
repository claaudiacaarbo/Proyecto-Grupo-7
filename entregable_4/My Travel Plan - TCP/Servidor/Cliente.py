import json
import sys
from datetime import date
from pathlib import Path
from socket import AF_INET, SOCK_STREAM, socket

carpeta_programa = (
    Path(__file__).resolve().parents[1]
    / "Código My Travel Plan" / "My Travel Plan" / "programa"
)
sys.path.insert(0, str(carpeta_programa))

from planificador import (
    pedir_alquiler,
    pedir_cabina,
    pedir_entero_opcional,
    pedir_entero_positivo,
    pedir_fecha,
    pedir_intervalo_horario,
    pedir_presupuesto,
    pedir_si_opcional,
    pedir_texto,
    pedir_transmision,
)

# Recoger los datos con las funciones del planificador final.
datos = {
    "ciudad_origen": pedir_texto("Ciudad de origen: "),
    "pais_origen": pedir_texto("País de origen: "),
    "ciudad_destino": pedir_texto("Ciudad de destino: "),
    "pais_destino": pedir_texto("País de destino: "),
}

# INICIO BLOQUE GENERADO CON IA
ida = pedir_fecha("Fecha de ida", date.today(), "La ida debe ser hoy o después.")
vuelta = pedir_fecha("Fecha de vuelta", ida, "La vuelta no puede ser anterior a la ida.")
datos["fecha_ida"] = ida.isoformat()
datos["fecha_vuelta"] = vuelta.isoformat()
# FIN BLOQUE GENERADO CON IA

viajeros = pedir_entero_positivo(
    "Número de viajeros: ", "Introduce un número entero mayor que cero."
)
datos["num_viajeros"] = viajeros

print("\nFILTROS OPCIONALES DE VUELO")
horas_ida = pedir_intervalo_horario("la ida")
horas_vuelta = pedir_intervalo_horario("la vuelta")
datos["filtros_vuelo"] = [*horas_ida, *horas_vuelta, pedir_cabina()]

print("\nFILTROS OPCIONALES DE ALOJAMIENTO")
datos["habitaciones"] = pedir_entero_opcional(
    "Número de habitaciones (Intro para 1): ", 1
)
datos["desayuno"] = pedir_si_opcional("¿Exigir desayuno incluido? (s o Intro): ")
datos["parking"] = pedir_si_opcional("¿Exigir parking gratuito? (s o Intro): ")

# INICIO BLOQUE GENERADO CON IA
datos["presupuesto"] = str(pedir_presupuesto())  
# FIN BLOQUE GENERADO CON IA

datos["alquilar_coche"] = pedir_alquiler()
datos["edad_conductor"] = None
datos["asientos"] = viajeros
datos["transmision"] = None

if datos["alquilar_coche"]:
    datos["edad_conductor"] = pedir_entero_positivo(
        "Edad del conductor: ", "Introduce una edad en años mayor que cero."
    )
    datos["asientos"] = pedir_entero_opcional(
        f"Asientos mínimos (Intro para {viajeros}): ", viajeros, minimo=viajeros
    )
    datos["transmision"] = pedir_transmision()

# Cliente TCP de la Unidad 5.
serverName = "127.0.0.1"
serverPort = 12000
clientSocket = socket(AF_INET, SOCK_STREAM)

try:
    clientSocket.connect((serverName, serverPort))

    mensaje = json.dumps(datos, ensure_ascii=False) + "\n"
    clientSocket.sendall(mensaje.encode("utf-8"))

    print("\nEsperando el resumen del servidor...")
    respuesta = bytearray()

    while True:
        parte = clientSocket.recv(4096)
        if not parte:
            break
        respuesta.extend(parte)

    print(respuesta.decode("utf-8"))
finally:
    clientSocket.close()