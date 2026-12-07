import json
import sys
from contextlib import redirect_stdout
from datetime import date
from decimal import Decimal, InvalidOperation
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from io import StringIO
from pathlib import Path
from socket import AF_INET, SOCK_STREAM, socket
from threading import Thread

carpeta_programa = (
    Path(__file__).resolve().parents[1]
    / "Código My Travel Plan" / "My Travel Plan" / "programa"
)
sys.path.insert(0, str(carpeta_programa))

from planificador import planificar_viaje

# INICIO BLOQUE GENERADO CON IA
class ServidorMapa(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=carpeta_programa / "modulos", **kwargs)

    def send_head(self):
        if self.path != "/mapa_ruta.html":
            self.send_error(404)
            return None
        return super().send_head()

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()
# FIN BLOQUE GENERADO CON IA


# Servidor TCP de la Unidad 5 y la PL 8.
serverPort = 12000
serverSocket = socket(AF_INET, SOCK_STREAM)
serverSocket.bind(("127.0.0.1", serverPort))
serverSocket.listen()

# INICIO BLOQUE GENERADO CON IA
# El mapa se sirve por HTTP local mientras se ejecuta el servidor TCP.
servidor_mapa = ThreadingHTTPServer(("127.0.0.1", 0), ServidorMapa)
Thread(target=servidor_mapa.serve_forever, daemon=True).start()
url_mapa = f"http://127.0.0.1:{servidor_mapa.server_port}/mapa_ruta.html"
# FIN BLOQUE GENERADO CON IA

print("Servidor preparado en el puerto", serverPort)

while True:
    connectionSocket, addr = serverSocket.accept()

    try:
        peticion = bytearray()
        while not peticion.endswith(b"\n"):
            parte = connectionSocket.recv(4096)
            if not parte:
                break
            peticion.extend(parte)

        if not peticion.endswith(b"\n"):
            continue

        try:
            datos = json.loads(peticion.decode("utf-8"))

            # INICIO BLOQUE GENERADO CON IA
            datos["fecha_ida"] = date.fromisoformat(datos["fecha_ida"])
            datos["fecha_vuelta"] = date.fromisoformat(datos["fecha_vuelta"])
            datos["presupuesto"] = Decimal(datos["presupuesto"])
            # FIN BLOQUE GENERADO CON IA

            salida = StringIO()
            with redirect_stdout(salida):
                planificar_viaje(datos, url_mapa)
            respuesta = salida.getvalue()
        except (KeyError, TypeError, ValueError, InvalidOperation) as error:
            respuesta = f"Error al procesar el viaje: {error}\n"

        connectionSocket.sendall(respuesta.encode("utf-8"))
    except OSError as error:
        print(f"Error de conexión con {addr}: {error}")
    finally:
        connectionSocket.close()