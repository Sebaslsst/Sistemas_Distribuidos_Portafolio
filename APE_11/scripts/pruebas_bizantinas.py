import json
import time
import urllib.request
from pathlib import Path

CARPETA = Path("evidencias/parte3")
CARPETA.mkdir(parents=True, exist_ok=True)

def peticion(nodo, ruta, metodo="GET", datos=None):
    url = f"http://localhost:{8100+nodo}/api/bizantino/{ruta}"
    cuerpo = json.dumps(datos).encode() if datos is not None else None

    solicitud = urllib.request.Request(
        url,
        data=cuerpo,
        method=metodo,
        headers={"Content-Type": "application/json"}
    )

    with urllib.request.urlopen(solicitud, timeout=5) as respuesta:
        return json.load(respuesta)

escenarios = [
    ("A", []),
    ("B", [1]),
    ("C", [1, 2])
]

resultados = []

for escenario, defectuosos in escenarios:

    print("\n" + "=" * 70)
    print(f"ESCENARIO {escenario}")
    print(f"Nodos bizantinos: {defectuosos or 'Ninguno'}")
    print("=" * 70)

    for nodo in range(1, 5):
        peticion(
            nodo,
            "configurar",
            "PUT",
            {"activo": nodo in defectuosos}
        )

    for repeticion in range(1, 4):

        transaccion = f"BIZ-{escenario}-{repeticion}"

        respuesta = peticion(
            4,
            "iniciar",
            "POST",
            {"transaccionId": transaccion}
        )

        ronda_id = respuesta["rondaId"]

        limite = time.monotonic() + 17

        while True:

            nodos = [
                peticion(nodo, f"rondas/{ronda_id}")
                for nodo in range(1, 5)
            ]

            if all(n["estado"] != "PENDIENTE" for n in nodos):
                break

            if time.monotonic() >= limite:
                break

            time.sleep(0.25)

        print(f"\nTransaccion: {transaccion}")
        print(f"Ronda: {ronda_id}")

        decisiones_honestas = []

        for nodo, resultado in enumerate(nodos, 1):

            tipo = "BIZANTINO" if nodo in defectuosos else "HONESTO"
            votos = resultado["votos"]

            si = list(votos.values()).count("SI")
            no = list(votos.values()).count("NO")

            print(
                f"Nodo {nodo} | {tipo:9} | "
                f"SI: {si} | NO: {no} | "
                f"{resultado['estado']}"
            )

            if nodo not in defectuosos:
                decisiones_honestas.append(resultado["estado"])

        completas = all(
            d not in ("PENDIENTE", "INCOMPLETA")
            for d in decisiones_honestas
        )

        acuerdo = completas and len(set(decisiones_honestas)) == 1

        print(
            "Acuerdo entre honestos:",
            "SI" if acuerdo else "NO"
        )

        resultados.append({
            "escenario": escenario,
            "transaccion": transaccion,
            "rondaId": ronda_id,
            "bizantinos": defectuosos,
            "acuerdo_honestos": acuerdo,
            "nodos": nodos
        })

        (CARPETA / "resultados.json").write_text(
            json.dumps(resultados, indent=4, ensure_ascii=False)
        )

        time.sleep(0.5)

for nodo in range(1, 5):
    peticion(nodo, "configurar", "PUT", {"activo": False})

print("\n" + "=" * 70)
print("RESUMEN DE EXPERIMENTOS")
print("=" * 70)

for escenario, defectuosos in escenarios:

    pruebas = [
        r for r in resultados
        if r["escenario"] == escenario
    ]

    acuerdos = sum(r["acuerdo_honestos"] for r in pruebas)

    print(
        f"Escenario {escenario} | "
        f"Bizantinos: {len(defectuosos)} | "
        f"Acuerdos: {acuerdos}/{len(pruebas)}"
    )

print("\nResultados guardados correctamente.")
