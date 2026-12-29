import csv
import json
import subprocess
from decimal import Decimal

archivo = "capturas/cristian-pc2.pcap"

comando = [
    "tshark", "-r", archivo,
    "-Y", "tcp.len > 0 || udp.port == 5001",
    "-T", "fields",
    "-e", "frame.number",
    "-e", "frame.time_epoch",
    "-e", "tcp.payload",
    "-e", "udp.payload"
]

salida = subprocess.check_output(comando, text=True)

solicitudes = {}

print("PROTOCOLO | SOLICITUD | RESPUESTA | RTT CAPTURA (ms)")
print("-" * 62)

with open(
    "evidencias/cristian/rtt-captura.csv",
    "w", newline=""
) as archivo_csv:

    writer = csv.writer(archivo_csv)
    writer.writerow([
        "protocolo", "id", "trama_solicitud",
        "trama_respuesta", "rtt_ms"
    ])

    for linea in salida.splitlines():
        campos = linea.split("\t")

        if len(campos) != 4:
            continue

        trama, tiempo, tcp, udp = campos
        protocolo = "TCP" if tcp else "UDP"
        payload = tcp or udp

        try:
            datos = json.loads(
                bytes.fromhex(payload.replace(":", ""))
            )
        except (ValueError, UnicodeError):
            continue

        identificador = datos.get("id")

        if not identificador:
            continue

        instante = Decimal(tiempo)

        if "nodo" in datos:
            solicitudes[identificador] = (trama, instante)

        elif "t2_ns" in datos and identificador in solicitudes:
            anterior, inicio = solicitudes.pop(identificador)

            rtt = (instante - inicio) * 1000

            print(
                f"{protocolo:9} | {anterior:>9} | "
                f"{trama:>9} | {rtt:>12.3f}"
            )

            writer.writerow([
                protocolo, identificador, anterior,
                trama, f"{rtt:.6f}"
            ])
