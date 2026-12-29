import json

from pathlib import Path

envios = {}
recepciones = {}
confirmaciones = set()
finales = {}
locales = 0
errores = []


def precede(a, b):

    return (
        all(x <= y for x, y in zip(a, b))
        and any(x < y for x, y in zip(a, b))
    )


for i in range(1, 6):

    nodo = f"pc{i}"
    indice = i - 1
    vector = [0] * 5

    ruta = Path(f"evidencias/vectoriales/{nodo}.log")

    eventos = [
        json.loads(linea)
        for linea in ruta.read_text().splitlines()
        if linea.strip()
    ]

    for e in eventos:

        tipo = e["evento"]

        if tipo in ("ENVIO", "LOCAL", "RECEPCION"):

            esperado = vector.copy()

            if tipo == "RECEPCION":

                esperado = [
                    max(a, b)
                    for a, b in zip(
                        vector,
                        e["vector_recibido"]
                    )
                ]

            esperado[indice] += 1

            if (
                e["anterior"] != vector
                or e["vector"] != esperado
            ):
                errores.append(f"Vector incorrecto en {nodo}")

            vector = e["vector"]

            if tipo == "ENVIO":

                envios[e["id"]] = e

            elif tipo == "RECEPCION":

                recepciones[e["id"]] = e

            else:

                locales += 1

        elif tipo == "CONFIRMADO":

            confirmaciones.add(e["id"])

        elif tipo == "ERROR":

            errores.append(str(e))

    finales[nodo] = vector

print("===== VALIDACION CAUSAL =====")

for identificador, envio in envios.items():

    recepcion = recepciones.get(identificador)

    valido = (
        recepcion is not None
        and envio["nodo"] == recepcion["origen"]
        and envio["destino"] == recepcion["nodo"]
        and envio["vector"] == recepcion["vector_recibido"]
        and precede(envio["vector"], recepcion["vector"])
        and identificador in confirmaciones
    )

    print(f"\n{envio['nodo']} --> {envio['destino']}")
    print("Envio:", envio["vector"])
    print("Recepcion:", recepcion["vector"] if recepcion else None)
    print("Estado:", "CORRECTO" if valido else "ERROR")

    if not valido:
        errores.append(f"Error causal: {identificador}")

a = json.loads(
    Path("evidencias/vectoriales/evento-a.json").read_text()
)["vector_envio"]

b = json.loads(
    Path("evidencias/vectoriales/evento-b.json").read_text()
)["vector_envio"]

concurrentes = (
    a != b
    and not precede(a, b)
    and not precede(b, a)
)

print("\n===== VALIDACION DE CONCURRENCIA =====")
print("Evento A:", a)
print("Evento B:", b)
print("A precede a B:", precede(a, b))
print("B precede a A:", precede(b, a))
print("Concurrentes:", concurrentes)

if not concurrentes:
    errores.append("No se demostro concurrencia")

print("\n===== VECTORES FINALES =====")

for nodo, vector in finales.items():
    print(nodo, vector)

if not (
    len(envios) == 6
    and len(recepciones) == 6
    and len(confirmaciones) == 6
    and locales == 1
):
    errores.append("Cantidad inesperada de eventos")

print("\n===== RESUMEN FINAL =====")
print("Envios:", len(envios))
print("Recepciones:", len(recepciones))
print("Confirmaciones:", len(confirmaciones))
print("Eventos locales:", locales)
print("Errores:", len(errores))

for error in errores:
    print(error)

if errores:
    raise SystemExit(1)

print("VALIDACION VECTORIAL EXITOSA")
