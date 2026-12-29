import csv
import re
import math

from pathlib import Path
from statistics import mean, pstdev

series = {
    "Cristian TCP": [],
    "Cristian UDP": [],
    "Berkeley": [],
    "Lamport": [],
    "Vectoriales": []
}

ids = {}

for protocolo in ("tcp", "udp"):

    texto = Path(
        f"evidencias/cristian/pc2-{protocolo}-final.log"
    ).read_text()

    ids[protocolo.upper()] = set(
        re.findall(r"^\[ID\]\s+(\S+)", texto, re.MULTILINE)
    )

with open("evidencias/cristian/rtt-captura.csv") as f:

    for fila in csv.DictReader(f):

        protocolo = fila["protocolo"].upper()

        if fila["id"] in ids[protocolo]:

            series[f"Cristian {protocolo}"].append(
                float(fila["rtt_ms"])
            )

for algoritmo, nombre in [
    ("berkeley", "Berkeley"),
    ("lamport", "Lamport"),
    ("vectoriales", "Vectoriales")
]:

    with open(f"evidencias/{algoritmo}/rtt-captura.csv") as f:

        for fila in csv.DictReader(f):

            valor = fila.get("rtt_ms") or fila["rtt_pcap_ms"]

            series[nombre].append(float(valor))

if any(not valores for valores in series.values()):
    raise SystemExit("Faltan mediciones de uno o mas algoritmos")

destino = Path("evidencias/comparativo")

print("ALGORITMO | MUESTRAS | MEDIA | MIN | MAX | DESV. EST.")
print("-" * 76)

with open(destino / "resumen-rtt.csv", "w", newline="") as f:

    escritor = csv.writer(f)

    escritor.writerow([
        "algoritmo", "muestras", "promedio_ms",
        "minimo_ms", "maximo_ms", "desviacion_ms"
    ])

    for nombre, valores in series.items():

        fila = [
            nombre,
            len(valores),
            round(mean(valores), 3),
            round(min(valores), 3),
            round(max(valores), 3),
            round(pstdev(valores), 3)
        ]

        escritor.writerow(fila)

        print(
            f"{nombre:13} | {len(valores):8} | "
            f"{mean(valores):5.3f} | "
            f"{min(valores):5.3f} | "
            f"{max(valores):5.3f} | "
            f"{pstdev(valores):5.3f}"
        )

ancho, alto = 1100, 620
x0, y0 = 90, 450
w, h = 920, 360

maximo = math.ceil(
    max(max(v) for v in series.values()) * 2
) / 2

cantidad = max(len(v) for v in series.values())

colores = [
    "#2563eb", "#ea580c", "#16a34a",
    "#9333ea", "#0891b2"
]

svg = [
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{ancho}" height="{alto}" viewBox="0 0 {ancho} {alto}">',
    '<rect width="100%" height="100%" fill="white"/>',
    '<g font-family="sans-serif" fill="#172033">',
    '<text x="550" y="36" text-anchor="middle" font-size="24" font-weight="bold">Variacion del RTT por algoritmo</text>',
    '<text x="550" y="60" text-anchor="middle" font-size="14">Mediciones obtenidas de capturas Wireshark / TShark</text>'
]

for i in range(7):

    valor = maximo * i / 6
    y = y0 - h * i / 6

    svg.append(
        f'<line x1="{x0}" y1="{y}" x2="{x0+w}" y2="{y}" stroke="#e2e8f0"/>'
    )

    svg.append(
        f'<text x="{x0-12}" y="{y+5}" text-anchor="end" font-size="12">{valor:.2f}</text>'
    )

for i in range(cantidad):

    x = x0 + w * i / max(1, cantidad - 1)

    svg.append(
        f'<text x="{x}" y="{y0+22}" text-anchor="middle" font-size="11">{i+1}</text>'
    )

for (nombre, valores), color in zip(series.items(), colores):

    puntos = [
        (
            x0 + w * i / max(1, cantidad - 1),
            y0 - h * valor / maximo
        )
        for i, valor in enumerate(valores)
    ]

    lista = " ".join(f"{x},{y}" for x, y in puntos)

    svg.append(
        f'<polyline points="{lista}" fill="none" stroke="{color}" stroke-width="2.5"/>'
    )

    for x, y in puntos:

        svg.append(
            f'<circle cx="{x}" cy="{y}" r="4" fill="{color}"/>'
        )

for i, (nombre, color) in enumerate(zip(series, colores)):

    x = 90 + i * 195

    svg.append(
        f'<rect x="{x}" y="525" width="16" height="12" fill="{color}"/>'
    )

    svg.append(
        f'<text x="{x+23}" y="536" font-size="14">{nombre}</text>'
    )

svg.extend([
    '<text x="550" y="495" text-anchor="middle" font-size="14">Indice de muestra por algoritmo</text>',
    '<text x="25" y="270" transform="rotate(-90 25 270)" text-anchor="middle" font-size="14">RTT (ms)</text>',
    '<text x="550" y="580" text-anchor="middle" font-size="13">Cristian: PC2, sin calibracion. Las series pertenecen a experimentos independientes.</text>',
    "</g></svg>"
])

(destino / "variacion-rtt.svg").write_text(
    "\n".join(svg)
)

print("\nGrafica y resumen CSV generados correctamente.")
