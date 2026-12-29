import json

from pathlib import Path
from collections import Counter

envios = []
recepciones = {}
confirmaciones = {}
finales = {}
errores = []

for i in range(1, 6):

    nodo = f"pc{i}"
    ruta = Path(f"evidencias/lamport/{nodo}.log")
    eventos = [
        json.loads(linea)
        for linea in ruta.read_text().splitlines()
        if linea.strip()
    ]

    reloj = 0

    for e in eventos:

        tipo = e["evento"]

        if tipo == "ENVIO":

            if e["anterior"] != reloj or e["reloj"] != reloj + 1:
                errores.append(f"Envio invalido en {nodo}")

            reloj = e["reloj"]
            envios.append(e)

        elif tipo == "RECEPCION":

            esperado = max(reloj, e["reloj_recibido"]) + 1

            if e["anterior"] != reloj or e["reloj"] != esperado:
                errores.append(f"Recepcion invalida en {nodo}")

            reloj = e["reloj"]
            recepciones[e["id"]] = e

        elif tipo == "CONFIRMADO":

            confirmaciones[e["id"]] = e

        elif tipo == "ERROR":

            errores.append(str(e))

    finales[nodo] = reloj

print("===== VALIDACION DEL ORDEN CAUSAL =====")

print("ORIGEN | DESTINO | ENVIO | RECEPCION | ESTADO")
print("-" * 51)

for envio in envios:

    recepcion = recepciones.get(envio["id"])

    valido = (
        recepcion is not None
        and envio["nodo"] == recepcion["origen"]
        and envio["destino"] == recepcion["nodo"]
        and envio["reloj"] == recepcion["reloj_recibido"]
        and envio["reloj"] < recepcion["reloj"]
        and envio["id"] in confirmaciones
    )

    recibido = recepcion["reloj"] if recepcion else "-"

    print(
        f"{envio['nodo']:6} | "
        f"{envio['destino']:7} | "
        f"{envio['reloj']:5} | "
        f"{recibido!s:9} | "
        f"{'CORRECTO' if valido else 'ERROR'}"
    )

    if not valido:
        errores.append(f"Mensaje invalido: {envio['id']}")

print("\n===== RESUMEN POR NODO =====")

for nodo, reloj in finales.items():

    enviados = [
        e for e in envios if e["nodo"] == nodo
    ]

    destinos = {e["destino"] for e in enviados}

    cantidad_recibidos = sum(
        e["nodo"] == nodo
        for e in recepciones.values()
    )

    print(
        f"{nodo} | Enviados: {len(enviados)} | "
        f"Recibidos: {cantidad_recibidos} | "
        f"Destinos: {len(destinos)} | "
        f"Reloj final: {reloj}"
    )

    if len(enviados) != 3 or len(destinos) != 3:
        errores.append(f"Cantidad incorrecta en {nodo}")

    if cantidad_recibidos != 3:
        errores.append(f"Recepciones incorrectas en {nodo}")

if not (
    len(envios) == 15
    and len(recepciones) == 15
    and len(confirmaciones) == 15
):
    errores.append("Cantidad total incorrecta")

print("\n===== RESULTADO FINAL =====")
print(f"Envios: {len(envios)}")
print(f"Recepciones: {len(recepciones)}")
print(f"Confirmaciones: {len(confirmaciones)}")
print(f"Errores: {len(errores)}")

for error in errores:
    print(error)

if errores:
    raise SystemExit(1)

print("VALIDACION DE LAMPORT EXITOSA")
