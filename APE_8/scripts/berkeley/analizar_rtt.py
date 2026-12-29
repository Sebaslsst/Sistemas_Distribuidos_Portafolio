import csv
import json
import subprocess

from decimal import Decimal
from collections import Counter

comando = [
    "tshark",
    "-r", "capturas/berkeley-pc1.pcap",
    "-Y", "tcp.port == 5002 && tcp.len > 0",
    "-T", "fields",
    "-e", "frame.number",
    "-e", "frame.time_relative",
    "-e", "tcp.stream",
    "-e", "tcp.payload"
]

salida = subprocess.check_output(
    comando, text=True
)

flujos = {}

for linea in salida.splitlines():

    trama, tiempo, flujo, payload = linea.split("\t")

    mensaje = json.loads(
        bytes.fromhex(payload.replace(":", ""))
    )

    tipo = mensaje["tipo"]

    registro = {
        "trama": int(trama),
        "tiempo": Decimal(tiempo),
        "mensaje": mensaje
    }

    datos = flujos.setdefault(flujo, {})

    if tipo in ("CONSULTA", "AJUSTE"):
        datos.setdefault("solicitud", registro)

    elif tipo in ("RESPUESTA", "CONFIRMACION"):
        datos.setdefault("respuesta", registro)

resultados = []
consultas = Counter()

for flujo, datos in sorted(
    flujos.items(),
    key=lambda item: item[1]["solicitud"]["trama"]
):

    if not {"solicitud", "respuesta"} <= datos.keys():
        raise RuntimeError(f"Flujo incompleto: {flujo}")

    solicitud = datos["solicitud"]
    respuesta = datos["respuesta"]

    nodo = respuesta["mensaje"]["nodo"]
    tipo = solicitud["mensaje"]["tipo"]

    rtt = (
        respuesta["tiempo"] - solicitud["tiempo"]
    ) * 1000

    if tipo == "CONSULTA":

        consultas[nodo] += 1

        fase = (
            "Consulta inicial"
            if consultas[nodo] == 1
            else "Verificacion"
        )

    else:
        fase = "Ajuste"

    resultados.append([
        nodo,
        fase,
        solicitud["trama"],
        respuesta["trama"],
        f"{rtt:.3f}"
    ])

print("NODO | FASE             | SOL. | RESP. | RTT (ms)")
print("-" * 58)

for nodo, fase, solicitud, respuesta, rtt in resultados:

    print(
        f"{nodo:4} | {fase:16} | "
        f"{solicitud:4} | {respuesta:5} | {rtt:>8}"
    )

with open(
    "evidencias/berkeley/rtt-captura.csv",
    "w",
    newline=""
) as archivo:

    escritor = csv.writer(archivo)

    escritor.writerow([
        "nodo",
        "fase",
        "trama_solicitud",
        "trama_respuesta",
        "rtt_ms"
    ])

    escritor.writerows(resultados)

print("\n===== RESUMEN =====")

for fase, cantidad in Counter(
    fila[1] for fila in resultados
).items():
    print(f"{fase}: {cantidad}")

print(f"Total intercambios: {len(resultados)}")
