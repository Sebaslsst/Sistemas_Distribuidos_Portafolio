#!/usr/bin/env python3

import argparse
import json
import os
import socket
import socketserver
import time

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

PUERTO = 5002
NODO = socket.gethostname()

NODOS = {
    f"pc{i}": f"192.168.56.{i + 9}"
    for i in range(1, 6)
}


def utc(ns=None):
    if ns is None:
        ns = time.time_ns()

    return datetime.fromtimestamp(
        ns / 1_000_000_000,
        timezone.utc
    ).isoformat()


def verificar_entorno():

    if os.geteuid() != 0:
        raise SystemExit("Ejecutar con sudo dentro de la MV")

    if NODO not in NODOS:
        raise SystemExit("Nodo no autorizado")

    producto = Path(
        "/sys/class/dmi/id/product_name"
    ).read_text().strip()

    if "virtualbox" not in producto.lower():
        raise SystemExit("Solo permitido en VirtualBox")


def ajustar_reloj(offset_ns):

    time.clock_settime_ns(
        time.CLOCK_REALTIME,
        time.time_ns() + offset_ns
    )


def inducir_desfase(segundos):

    print(f"[NODO] {NODO}")
    print(f"[HORA ORIGINAL] {utc()}")
    print(f"[DESFASE INDUCIDO] {segundos} s")

    ajustar_reloj(int(segundos * 1_000_000_000))

    print(f"[HORA DESINCRONIZADA] {utc()}")


class Manejador(socketserver.StreamRequestHandler):

    def handle(self):

        self.request.settimeout(5)

        mensaje = json.loads(self.rfile.readline())
        tipo = mensaje["tipo"]

        if tipo == "CONSULTA":

            respuesta = {
                "tipo": "RESPUESTA",
                "nodo": NODO,
                "tiempo_ns": time.time_ns()
            }

            print(
                f"[CONSULTA RECIBIDA] "
                f"{mensaje['origen']} | {utc()}"
            )

        elif tipo == "AJUSTE":

            offset = int(mensaje["offset_ns"])

            print(f"[HORA ANTES] {utc()}")
            print(f"[CORRECCION] {offset / 1e9:+.9f} s")

            ajustar_reloj(offset)

            respuesta = {
                "tipo": "CONFIRMACION",
                "nodo": NODO,
                "tiempo_ns": time.time_ns()
            }

            print(f"[HORA AJUSTADA] {utc()}")

        else:
            return

        self.wfile.write(
            (json.dumps(respuesta) + "\n").encode()
        )


class Servidor(socketserver.ThreadingTCPServer):

    allow_reuse_address = True
    daemon_threads = True


def agente(desfase):

    inducir_desfase(desfase)

    with Servidor(
        (NODOS[NODO], PUERTO),
        Manejador
    ) as servidor:

        print(f"[AGENTE ACTIVO] {NODOS[NODO]}:{PUERTO}")
        servidor.serve_forever()


def intercambiar(nodo, mensaje):

    with socket.create_connection(
        (NODOS[nodo], PUERTO),
        timeout=5
    ) as conexion:

        with conexion.makefile("rb") as entrada:

            inicio = time.monotonic_ns()

            conexion.sendall(
                (json.dumps(mensaje) + "\n").encode()
            )

            respuesta = json.loads(entrada.readline())

            fin = time.monotonic_ns()
            tiempo_local = time.time_ns()

    return respuesta, fin - inicio, tiempo_local


def consultar(nodo):

    respuesta, rtt, local = intercambiar(
        nodo,
        {
            "tipo": "CONSULTA",
            "origen": NODO
        }
    )

    remoto = respuesta["tiempo_ns"]
    delay = rtt // 2

    estimado = remoto + delay
    offset = estimado - local

    return {
        "nodo": nodo,
        "rtt_ns": rtt,
        "delay_ns": delay,
        "offset_ns": offset,
        "remoto_ns": remoto
    }


def consultar_todos():

    participantes = [
        nodo for nodo in NODOS
        if nodo != NODO
    ]

    with ThreadPoolExecutor(max_workers=4) as pool:
        return list(pool.map(consultar, participantes))


def enviar_ajuste(nodo, offset):

    respuesta, _, _ = intercambiar(
        nodo,
        {
            "tipo": "AJUSTE",
            "origen": NODO,
            "offset_ns": offset
        }
    )

    if respuesta.get("tipo") != "CONFIRMACION":
        raise RuntimeError(f"Sin confirmacion de {nodo}")

    return respuesta


def coordinador(desfase):

    inducir_desfase(desfase)

    print("\n===== CONSULTA DE RELOJES =====")

    resultados = consultar_todos()

    offsets = {NODO: 0}

    for dato in resultados:

        nodo = dato["nodo"]
        offsets[nodo] = dato["offset_ns"]

        print(f"\n[NODO] {nodo}")
        print(f"[HORA REMOTA] {utc(dato['remoto_ns'])}")
        print(f"[RTT] {dato['rtt_ns'] / 1e6:.3f} ms")
        print(f"[DELAY] {dato['delay_ns'] / 1e6:.3f} ms")
        print(f"[OFFSET] {dato['offset_ns'] / 1e9:+.9f} s")

    # El promedio incluye al coordinador
    promedio = sum(offsets.values()) // len(offsets)

    referencia = time.time_ns()

    print("\n===== PROMEDIO GLOBAL =====")
    print(f"[HORA COORDINADOR] {utc(referencia)}")
    print(f"[PROMEDIO OFFSETS] {promedio / 1e9:+.9f} s")
    print(f"[HORA PROMEDIO] {utc(referencia + promedio)}")

    ajustes = {
        nodo: promedio - offset
        for nodo, offset in offsets.items()
    }

    print("\n===== CORRECCIONES CALCULADAS =====")

    for nodo, ajuste in ajustes.items():
        print(f"[AJUSTE] {nodo}: {ajuste / 1e9:+.9f} s")

    print("\n===== DISTRIBUCION DE AJUSTES =====")

    with ThreadPoolExecutor(max_workers=4) as pool:

        tareas = {
            nodo: pool.submit(
                enviar_ajuste, nodo, ajuste
            )
            for nodo, ajuste in ajustes.items()
            if nodo != NODO
        }

        for nodo, tarea in tareas.items():

            respuesta = tarea.result()

            print(
                f"[CONFIRMACION] {nodo} | "
                f"{utc(respuesta['tiempo_ns'])}"
            )

    ajustar_reloj(ajustes[NODO])

    print(f"[COORDINADOR AJUSTADO] {utc()}")

    print("\n===== VERIFICACION POSTERIOR =====")

    for muestra in range(1, 4):

        print(f"\n[MUESTRA] {muestra}")

        for dato in consultar_todos():

            print(
                f"[RESIDUAL] {dato['nodo']} | "
                f"Offset: {dato['offset_ns'] / 1e6:+.3f} ms | "
                f"RTT: {dato['rtt_ns'] / 1e6:.3f} ms"
            )

        time.sleep(0.2)

    print("\n[FIN] Sincronizacion Berkeley completada")


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "modo",
        choices=["coordinador", "agente"]
    )

    parser.add_argument(
        "--desfase",
        type=float,
        default=0
    )

    args = parser.parse_args()

    verificar_entorno()

    if args.modo == "coordinador":

        if NODO != "pc1":
            raise SystemExit("PC1 debe ser el coordinador")

        coordinador(args.desfase)

    else:

        if NODO == "pc1":
            raise SystemExit("PC1 no debe ser agente")

        agente(args.desfase)
