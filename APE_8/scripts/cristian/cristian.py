import argparse
import datetime
import json
import os
import socket
import socketserver
import threading
import time
import uuid

SERVIDOR = "192.168.56.10"
PUERTO = 5001


def utc(ns):
    return datetime.datetime.fromtimestamp(
        ns / 1e9, datetime.timezone.utc
    ).isoformat(timespec="microseconds")


def respuesta(datos):
    solicitud = json.loads(datos)
    t2 = time.time_ns()

    print(
        f"[SOLICITUD] Nodo: {solicitud['nodo']} | "
        f"ID: {solicitud['id']} | UTC: {utc(t2)}",
        flush=True
    )

    return json.dumps({
        "id": solicitud["id"],
        "t2_ns": t2,
        "hora_utc": utc(t2)
    }).encode() + b"\n"


class ServidorUDP(socketserver.BaseRequestHandler):
    def handle(self):
        datos, sock = self.request
        sock.sendto(respuesta(datos), self.client_address)


class ServidorTCP(socketserver.StreamRequestHandler):
    def handle(self):
        datos = self.rfile.readline()
        if datos:
            self.wfile.write(respuesta(datos))
            self.wfile.flush()


class TCP(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


class UDP(socketserver.ThreadingUDPServer):
    allow_reuse_address = True
    daemon_threads = True


def servidor():
    tcp = TCP((SERVIDOR, PUERTO), ServidorTCP)
    udp = UDP((SERVIDOR, PUERTO), ServidorUDP)

    threading.Thread(
        target=tcp.serve_forever,
        daemon=True
    ).start()

    print(f"[SERVIDOR] {SERVIDOR}:{PUERTO}")
    print("[PROTOCOLOS] TCP y UDP")
    print(f"[HORA UTC] {utc(time.time_ns())}", flush=True)

    udp.serve_forever()


def consultar(protocolo):
    identificador = str(uuid.uuid4())

    solicitud = json.dumps({
        "id": identificador,
        "nodo": socket.gethostname()
    }).encode() + b"\n"

    tipo = (
        socket.SOCK_STREAM
        if protocolo == "tcp"
        else socket.SOCK_DGRAM
    )

    with socket.socket(socket.AF_INET, tipo) as sock:
        sock.settimeout(5)
        sock.connect((SERVIDOR, PUERTO))

        t1 = time.time_ns()
        inicio = time.monotonic_ns()

        sock.sendall(solicitud)

        if protocolo == "tcp":
            with sock.makefile("rb") as entrada:
                datos = entrada.readline()
        else:
            datos = sock.recv(4096)

        fin = time.monotonic_ns()
        t3 = time.time_ns()

    mensaje = json.loads(datos)

    if mensaje["id"] != identificador:
        raise RuntimeError("Respuesta incorrecta")

    t2 = mensaje["t2_ns"]
    rtt = fin - inicio
    delay = rtt // 2
    nuevo_tiempo = t2 + delay
    offset = nuevo_tiempo - t3

    print(f"\n[NODO] {socket.gethostname()}")
    print(f"[PROTOCOLO] {protocolo.upper()}")
    print(f"[ID] {identificador}")
    print(f"[T1] {utc(t1)}")
    print(f"[T2] {utc(t2)}")
    print(f"[T3] {utc(t3)}")
    print(f"[RTT] {rtt / 1e6:.3f} ms")
    print(f"[DELAY] {delay / 1e6:.3f} ms")
    print(f"[NUEVO TIEMPO] {utc(nuevo_tiempo)}")
    print(f"[OFFSET] {offset / 1e9:.6f} segundos")

    return nuevo_tiempo, fin


def cliente(args):
    if args.ajustar:
        if socket.gethostname() not in (
            "pc2", "pc3", "pc4", "pc5"
        ):
            raise RuntimeError(
                "Solo se permite ajustar los nodos cliente"
            )

        if os.geteuid() != 0:
            raise RuntimeError("Se requiere sudo")

        if args.inicio:
            time.sleep(max(0, args.inicio - time.time()))

        print(f"[HORA ORIGINAL] {utc(time.time_ns())}")

        time.clock_settime_ns(
            time.CLOCK_REALTIME,
            time.time_ns() + int(args.desfase * 1e9)
        )

        print(f"[DESFASE INDUCIDO] {args.desfase} segundos")
        print(f"[HORA DESINCRONIZADA] {utc(time.time_ns())}")

    nuevo, fin = consultar(args.protocolo)

    if args.ajustar:
        time.clock_settime_ns(
            time.CLOCK_REALTIME,
            nuevo + time.monotonic_ns() - fin
        )

        print(f"[RELOJ AJUSTADO] {utc(time.time_ns())}")

        for _ in range(args.muestras):
            time.sleep(0.2)
            print("\n===== VERIFICACION POSTERIOR =====")
            consultar(args.protocolo)


parser = argparse.ArgumentParser()
parser.add_argument("modo", choices=["servidor", "cliente"])
parser.add_argument("--protocolo", choices=["tcp", "udp"], default="tcp")
parser.add_argument("--ajustar", action="store_true")
parser.add_argument("--desfase", type=float, default=-300)
parser.add_argument("--inicio", type=float)
parser.add_argument("--muestras", type=int, default=3)
args = parser.parse_args()

if args.modo == "servidor":
    servidor()
else:
    cliente(args)
