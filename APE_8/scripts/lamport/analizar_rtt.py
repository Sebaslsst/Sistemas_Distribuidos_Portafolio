import csv
import json
import subprocess

from decimal import Decimal
from pathlib import Path
from statistics import mean

resultados = []

for i in range(1, 6):

    nodo = f"pc{i}"

    comando = [
        "tshark",
        "-r", f"capturas/lamport-{nodo}.pcap",
        "-Y", "tcp.port == 5003 && tcp.len > 0",
        "-T", "fields",
        "-e", "frame.number",
        "-e", "frame.time_relative",
        "-e", "tcp.payload"
    ]

    paquetes = subprocess.check_output(
        comando, text=True
    )

    mensajes = {}
    confirmaciones = {}

    for linea in paquetes.splitlines():

        trama, tiempo, payload = linea.split("\t")

        mensaje = json.loads(
            bytes.fromhex(payload.replace(":", ""))
        )

        tipo = mensaje["tipo"]

        if tipo == "MENSAJE" and mensaje["origen"] == nodo:

            mensajes.setdefault(
                mensaje["id"],
                (int(trama), Decimal(tiempo), mensaje)
            )

        elif tipo == "ACK":

            confirmaciones.setdefault(
                mensaje["id"],
                (int(trama), Decimal(tiempo))
            )

    eventos = [
        json.loads(linea)
        for linea in Path(
            f"evidencias/lamport/{nodo}.log"
        ).read_text().splitlines()
        if linea.strip()
    ]

    rtt_app = {
        e["id"]: e["rtt_ms"]
        for e in eventos
        if e["evento"] == "CONFIRMADO"
    }

    for identificador, datos in mensajes.items():

        trama, tiempo, mensaje = datos

        trama_ack, tiempo_ack = confirmaciones[identificador]

        rtt = float((tiempo_ack - tiempo) * 1000)

        resultados.append([
            nodo,
            mensaje["destino"],
            mensaje["reloj"],
            trama,
            trama_ack,
            round(rtt, 3),
            rtt_app[identificador]
        ])

print("ORIGEN | DESTINO | RELOJ | RTT PCAP | RTT PYTHON")
print("-" * 65)

for origen, destino, reloj, sol, ack, pcap, app in resultados:

    print(
        f"{origen:6} | {destino:7} | {reloj:5} | "
        f"{pcap:8.3f} | {app:10.3f} ms"
    )

with open(
    "evidencias/lamport/rtt-captura.csv",
    "w",
    newline=""
) as archivo:

    escritor = csv.writer(archivo)

    escritor.writerow([
        "origen", "destino", "reloj",
        "trama_envio", "trama_ack",
        "rtt_pcap_ms", "rtt_python_ms"
    ])

    escritor.writerows(resultados)

print("\n===== RESUMEN =====")
print(f"Intercambios: {len(resultados)}")
print(f"RTT promedio PCAP: {mean(r[5] for r in resultados):.3f} ms")
print(f"RTT promedio Python: {mean(r[6] for r in resultados):.3f} ms")
print(f"RTT minimo PCAP: {min(r[5] for r in resultados):.3f} ms")
print(f"RTT maximo PCAP: {max(r[5] for r in resultados):.3f} ms")

if len(resultados) != 15:
    raise SystemExit("Cantidad de intercambios inesperada")
