#!/usr/bin/env python3

import argparse
import json
import socket
import socketserver
import threading
import time
import uuid

from datetime import datetime, timezone

PUERTO = 5003
NODO = socket.gethostname()

NODOS = {
    f"pc{i}": f"192.168.56.{i + 9}"
    for i in range(1, 6)
}

RELOJ = 0
LOCK = threading.Lock()


def registrar(evento, **datos):

    registro = {
        "evento": evento,
        "nodo": NODO,
        "utc": datetime.now(timezone.utc).isoformat(),
        **datos
    }

    print(json.dumps(registro), flush=True)


def escribir(conexion, mensaje):

    conexion.sendall(
        (json.dumps(mensaje) + "\n").encode()
    )


def intercambiar(destino, mensaje):

    with socket.create_connection(
        (destino, PUERTO), timeout=5
    ) as conexion:

        escribir(conexion, mensaje)

        with conexion.makefile("rb") as entrada:
            return json.loads(entrada.readline())


def enviar(destino, texto):

    global RELOJ

    if destino not in NODOS or destino == NODO:
        raise ValueError("Destino invalido")

    identificador = str(uuid.uuid4())

    with socket.create_connection(
        (NODOS[destino], PUERTO),
        timeout=5
    ) as conexion:

        with LOCK:

            anterior = RELOJ
            RELOJ += 1

            mensaje = {
                "tipo": "MENSAJE",
                "id": identificador,
                "origen": NODO,
                "destino": destino,
                "reloj": RELOJ,
                "texto": texto
            }

            registrar(
                "ENVIO",
                id=identificador,
                destino=destino,
                anterior=anterior,
                reloj=RELOJ,
                texto=texto
            )

            inicio = time.monotonic_ns()

            escribir(conexion, mensaje)

        with conexion.makefile("rb") as entrada:
            respuesta = json.loads(entrada.readline())

        rtt = (time.monotonic_ns() - inicio) / 1e6

    if respuesta.get("id") != identificador:
        raise RuntimeError("Confirmacion invalida")

    if respuesta.get("tipo") != "ACK":
        raise RuntimeError("Mensaje no confirmado")

    registrar(
        "CONFIRMADO",
        id=identificador,
        destino=destino,
        rtt_ms=round(rtt, 3)
    )

    return {
        "tipo": "OK",
        "id": identificador,
        "reloj_envio": mensaje["reloj"],
        "rtt_ms": round(rtt, 3)
    }


def recibir(mensaje):

    global RELOJ

    remoto = int(mensaje["reloj"])

    with LOCK:

        anterior = RELOJ

        RELOJ = max(RELOJ, remoto) + 1

        registrar(
            "RECEPCION",
            id=mensaje["id"],
            origen=mensaje["origen"],
            anterior=anterior,
            reloj_recibido=remoto,
            reloj=RELOJ,
            texto=mensaje["texto"]
        )

    return {
        "tipo": "ACK",
        "id": mensaje["id"]
    }


class Manejador(socketserver.StreamRequestHandler):

    def handle(self):

        self.request.settimeout(5)

        try:

            mensaje = json.loads(self.rfile.readline())

            tipo = mensaje["tipo"]

            if tipo == "ENVIAR":

                if self.client_address[0] != NODOS[NODO]:
                    raise ValueError("Comando no local")

                respuesta = enviar(
                    mensaje["destino"],
                    mensaje["texto"]
                )

            elif tipo == "MENSAJE":

                if mensaje["destino"] != NODO:
                    raise ValueError("Destino incorrecto")

                if NODOS.get(mensaje["origen"]) != self.client_address[0]:
                    raise ValueError("Origen incorrecto")

                respuesta = recibir(mensaje)

            else:
                raise ValueError("Tipo de mensaje desconocido")

        except Exception as error:

            respuesta = {
                "tipo": "ERROR",
                "detalle": str(error)
            }

            registrar("ERROR", detalle=str(error))

        self.wfile.write(
            (json.dumps(respuesta) + "\n").encode()
        )


class Servidor(socketserver.ThreadingTCPServer):

    allow_reuse_address = True
    daemon_threads = True


def servidor():

    with Servidor(
        (NODOS[NODO], PUERTO),
        Manejador
    ) as servicio:

        registrar(
            "INICIO",
            reloj=RELOJ,
            direccion=NODOS[NODO],
            puerto=PUERTO
        )

        servicio.serve_forever()


if __name__ == "__main__":

    if NODO not in NODOS:
        raise SystemExit("Nodo no autorizado")

    parser = argparse.ArgumentParser()

    sub = parser.add_subparsers(
        dest="modo",
        required=True
    )

    sub.add_parser("servidor")

    cliente = sub.add_parser("enviar")

    cliente.add_argument(
        "destino",
        choices=list(NODOS)
    )

    cliente.add_argument("texto")

    args = parser.parse_args()

    if args.modo == "servidor":

        servidor()

    else:

        respuesta = intercambiar(
            NODOS[NODO],
            {
                "tipo": "ENVIAR",
                "destino": args.destino,
                "texto": args.texto
            }
        )

        print(json.dumps(respuesta, indent=2))

        if respuesta.get("tipo") != "OK":
            raise SystemExit(1)
