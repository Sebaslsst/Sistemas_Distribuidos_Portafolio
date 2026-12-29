# APE 8 - Sincronización de relojes en sistemas distribuidos

## Descripción

Implementación experimental de cuatro algoritmos de sincronización
de relojes y ordenamiento de eventos en un sistema distribuido:

- Cristian (TCP y UDP).
- Berkeley.
- Relojes lógicos de Lamport.
- Relojes vectoriales.

Los experimentos se realizaron sobre cinco máquinas virtuales Debian,
con comunicación real mediante sockets y análisis de tráfico
utilizando Wireshark y TShark.

## Arquitectura del laboratorio

| Equipo | Sistema | Dirección IP |
|--------|---------|--------------|
| Host | Linux Nobara | 192.168.56.1 |
| PC1 | Debian 13 | 192.168.56.10 |
| PC2 | Debian 13 | 192.168.56.11 |
| PC3 | Debian 13 | 192.168.56.12 |
| PC4 | Debian 13 | 192.168.56.13 |
| PC5 | Debian 13 | 192.168.56.14 |

Cada máquina virtual dispone de 1 GB de RAM, 1 CPU virtual y
un disco dinámico de 4 GB.

Se utilizaron dos adaptadores de red por máquina:

- Adaptador 1: NAT para acceso a Internet.
- Adaptador 2: Host-only para comunicación privada entre nodos.

PC1 actúa como servidor en Cristian y coordinador en Berkeley.
Lamport y los relojes vectoriales utilizan comunicación entre pares.

## Requisitos

En el equipo anfitrión:

- VirtualBox.
- Python 3.
- Cliente SSH.
- Wireshark y TShark.
- Git.

En cada máquina virtual Debian:

- Python 3.
- OpenSSH Server.
- Acceso administrativo mediante sudo.
- Configuración de red privada.

Los programas Python utilizan bibliotecas estándar, por lo que
no requieren instalar dependencias mediante pip.

## Descargar el repositorio

```bash
git clone https://github.com/Sebaslsst/Sistemas_Distribuidos_Portafolio.git
cd Sistemas_Distribuidos_Portafolio/APE_8
```

## Preparación del entorno

Crear cinco máquinas virtuales Debian minimal con nombres
APE8-PC1, APE8-PC2, APE8-PC3, APE8-PC4 y APE8-PC5.

Configurar los nombres de host internos como pc1, pc2, pc3, pc4 y pc5.

Crear una red host-only en VirtualBox:

```bash
VBoxManage hostonlyif create
VBoxManage hostonlyif ipconfig vboxnet0 --ip=192.168.56.1 --netmask=255.255.255.0
```

Estos comandos suponen que la interfaz asignada es vboxnet0.
Si ya existe una red host-only, verificar su configuración antes de crear otra.

Desactivar DHCP en esta red y asignar las direcciones estáticas
indicadas en la tabla de arquitectura.

En cada Debian instalar:

```bash
sudo apt update
sudo apt install python3 openssh-server tcpdump
sudo systemctl enable --now ssh
```

Configurar el segundo adaptador, normalmente enp0s8, utilizando
la dirección correspondiente a cada nodo.

Ejemplo para PC1:

```bash
sudo tee /etc/network/interfaces.d/ape8 <<'RED'
auto enp0s8
iface enp0s8 inet static
    address 192.168.56.10
    netmask 255.255.255.0
RED

sudo ifup enp0s8
```

Repetir la configuración con las IP correspondientes a PC2-PC5.

Si los nodos se crean mediante clonación, deben tener nombres de host,
direcciones MAC, identificadores de máquina y claves SSH independientes.
Se incluye el script `scripts/configurar-nodo.sh` como apoyo para
configurar los clones PC2-PC5. Debe ejecutarse únicamente dentro de
la máquina virtual correspondiente.

## Acceso SSH

Generar una clave para el laboratorio en el anfitrión:

```bash
ssh-keygen -t ed25519 -f "$HOME/.ssh/ape8_ed25519"
```

Definir el usuario configurado en Debian:

```bash
USUARIO=sebastian
KEY="$HOME/.ssh/ape8_ed25519"
```

Distribuir la clave pública:

```bash
for i in 10 11 12 13 14; do
    ssh-copy-id -i "$KEY.pub" "$USUARIO@192.168.56.$i"
done
```

Definir una función auxiliar en la terminal anfitriona:

```bash
nodo() {
    local n="$1"
    shift
    ssh -i "$KEY" "$USUARIO@192.168.56.$((n+9))" "$@"
}
```

## Distribuir los algoritmos

Desde la carpeta APE_8:

```bash
for i in 1 2 3 4 5; do
    nodo "$i" 'mkdir -p ~/ape8'

    scp -i "$KEY" \
        scripts/cristian/cristian.py \
        scripts/berkeley/berkeley.py \
        scripts/lamport/lamport.py \
        scripts/vectoriales/vectoriales.py \
        "$USUARIO@192.168.56.$((i+9)):~/ape8/"
done
```

## Puertos utilizados

| Algoritmo | Puerto | Protocolo |
|-----------|--------|-----------|
| Cristian | 5001 | TCP y UDP |
| Berkeley | 5002 | TCP |
| Lamport | 5003 | TCP |
| Vectoriales | 5004 | TCP |

## 1. Algoritmo de Cristian

Iniciar el servidor PC1 en una terminal anfitriona:

```bash
nodo 1 'python3 -u ~/ape8/cristian.py servidor'
```

Desde otra terminal con la función nodo configurada:

```bash
nodo 2 'python3 ~/ape8/cristian.py cliente --protocolo tcp'
nodo 3 'python3 ~/ape8/cristian.py cliente --protocolo udp'
```

Para reproducir el experimento de ajuste real, acceder por SSH a cada
cliente PC2-PC5 en terminales independientes.

Primero desactivar NTP dentro de cada máquina virtual:

```bash
sudo timedatectl set-ntp false
```

Realizar una calibración previa:

```bash
sudo python3 ~/ape8/cristian.py cliente \
    --protocolo tcp --ajustar --desfase 0 --muestras 0
```

Para el experimento simultáneo, obtener un instante futuro desde
el anfitrión con `date +%s`, sumar un margen suficiente y utilizar
el mismo instante UNIX en los cuatro clientes:

```bash
sudo python3 ~/ape8/cristian.py cliente \
    --protocolo tcp --ajustar --desfase -300 \
    --inicio INSTANTE_UNIX --muestras 3
```

Sustituir INSTANTE_UNIX por el valor numérico programado.

Repetir el experimento para UDP:

```bash
sudo python3 ~/ape8/cristian.py cliente \
    --protocolo udp --ajustar --desfase -300 --muestras 3
```

El programa registra los tiempos T1, T2 y T3, RTT, retraso
estimado, offset y ajuste del reloj.

Detener el servidor con Ctrl+C al finalizar.

## 2. Algoritmo de Berkeley

Acceder mediante SSH a los cuatro participantes en terminales
independientes. Desactivar NTP en cada máquina virtual.

Iniciar los agentes con estos desfases:

| Nodo | Desfase (segundos) |
|------|-------------------:|
| PC2 | +300 |
| PC3 | -300 |
| PC4 | +120 |
| PC5 | -120 |

Ejemplo en PC2:

```bash
sudo timedatectl set-ntp false
sudo python3 -u ~/ape8/berkeley.py agente --desfase 300
```

Repetir en PC3-PC5 con sus respectivos desfases.

En PC1 ejecutar:

```bash
sudo timedatectl set-ntp false
sudo python3 -u ~/ape8/berkeley.py coordinador --desfase 60
```

El coordinador consulta los relojes, compensa la latencia,
calcula el promedio de los cinco nodos, distribuye las
correcciones y verifica los offsets residuales.

Detener los agentes con Ctrl+C y restaurar NTP en todos los nodos:

```bash
sudo timedatectl set-ntp true
```

IMPORTANTE: los ajustes de relojes físicos deben ejecutarse
exclusivamente dentro de las máquinas virtuales del laboratorio.
No modificar el reloj del equipo anfitrión.

## 3. Relojes lógicos de Lamport

Iniciar `python3 -u ~/ape8/lamport.py servidor` en cada uno de
los cinco nodos, utilizando terminales SSH independientes.

Desde el equipo anfitrión ejecutar las tres rondas de mensajes:

```bash
for ronda in 1 2 3; do
    for i in 1 2 3 4 5; do
        destino=$(( (i+ronda-1)%5+1 ))
        nodo "$i" "python3 ~/ape8/lamport.py enviar pc$destino 'Mensaje ronda $ronda desde PC$i'"
    done
done
```

Se espera completar 15 envíos, 15 recepciones y 15 confirmaciones.

Cada recepción actualiza el contador mediante la regla:

L = max(L_local, L_recibido) + 1.

## 4. Relojes vectoriales

Detener los servicios Lamport e iniciar
`python3 -u ~/ape8/vectoriales.py servidor` en los cinco nodos.

Ejecutar dos envíos independientes hacia PC3:

```bash
nodo 2 "python3 ~/ape8/vectoriales.py enviar pc3 'Evento A independiente'" &
PID_A=$!

nodo 1 "python3 ~/ape8/vectoriales.py enviar pc3 'Evento B independiente'" &
PID_B=$!

wait "$PID_A"
wait "$PID_B"
```

Los vectores esperados son:

- Evento A: [0,1,0,0,0].
- Evento B: [1,0,0,0,0].

Ninguno precede causalmente al otro.

Ejecutar después:

```bash
for par in "3 4" "4 5" "5 1" "1 2"; do
    read -r origen destino <<< "$par"
    nodo "$origen" "python3 ~/ape8/vectoriales.py enviar pc$destino 'Propagacion causal desde PC$origen'"
done

nodo 5 "python3 ~/ape8/vectoriales.py local 'Evento interno PC5'"
```

Se esperan seis intercambios completos y un evento local.

## Captura de tráfico

En el anfitrión, VirtualBox permite capturar el tráfico del segundo
adaptador de red de cada máquina virtual.

Ejemplo para PC1:

```bash
mkdir -p reproduccion/capturas

VBoxManage controlvm "APE8-PC1" \
    nictracefile2 "$PWD/reproduccion/capturas/pc1-bruto.pcap"

VBoxManage controlvm "APE8-PC1" nictrace2 on
```

Ejecutar el algoritmo correspondiente y detener la captura:

```bash
VBoxManage controlvm "APE8-PC1" nictrace2 off
```

Filtrar el tráfico, por ejemplo para Berkeley:

```bash
tshark -r reproduccion/capturas/pc1-bruto.pcap \
    -Y 'tcp.port == 5002' \
    -F pcap -w reproduccion/capturas/berkeley-pc1.pcap

wireshark reproduccion/capturas/berkeley-pc1.pcap
```

Para Lamport y vectoriales, capturar los cinco nodos debido a
su arquitectura entre pares.

Las capturas de la ejecución original están disponibles
en el directorio `capturas/`.

## Reproducir el análisis de las evidencias publicadas

Desde la carpeta APE_8:

```bash
python3 scripts/cristian/analizar_rtt.py
python3 scripts/berkeley/analizar_rtt.py
python3 scripts/lamport/validar_lamport.py
python3 scripts/lamport/analizar_rtt.py
python3 scripts/vectoriales/validar_vectoriales.py
python3 scripts/vectoriales/analizar_rtt.py
python3 scripts/comparativo/analizar_latencias.py
```

Los analizadores utilizan los archivos publicados en `capturas/`
y `evidencias/`, por lo que permiten reproducir los cálculos
sin disponer de las cinco máquinas virtuales.

Para analizar una nueva ejecución, guardar los registros JSON de
cada nodo y las capturas filtradas con los nombres esperados por
los analizadores. Se recomienda utilizar una copia independiente
del repositorio para conservar intactas las evidencias originales.

## Resultados experimentales

| Algoritmo | Muestras | RTT medio PCAP (ms) |
|-----------|---------:|--------------------:|
| Cristian TCP | 4 | 2.268 |
| Cristian UDP | 4 | 1.317 |
| Berkeley | 20 | 1.033 |
| Lamport | 15 | 1.038 |
| Vectoriales | 6 | 1.178 |

Las muestras de Cristian corresponden a PC2, excluyendo la calibración.
Los experimentos tienen distintas cantidades de muestras, por lo que
la comparación es descriptiva.

- Conectividad: 40 paquetes ICMP recibidos de 40 enviados.
- Berkeley: máximo desfase residual estimado de 0.818 ms.
- Lamport: 15 mensajes confirmados sin errores de validación.
- Vectoriales: seis mensajes, un evento local y concurrencia demostrada.

La gráfica comparativa se encuentra en:

[evidencias/comparativo/variacion-rtt.svg](evidencias/comparativo/variacion-rtt.svg)

## Finalizar el laboratorio

Detener los servicios abiertos y restaurar NTP si fue desactivado.

Apagar las máquinas virtuales desde el anfitrión:

```bash
for i in 1 2 3 4 5; do
    VBoxManage controlvm "APE8-PC$i" acpipowerbutton
done

VBoxManage list runningvms
```

## Autor

Leonardo Sebastian Sánchez Torres  
Carrera de Computación  
Universidad Nacional de Loja

## Uso académico

El repositorio contiene código fuente, registros experimentales,
capturas de red filtradas y herramientas de análisis.

No se incluyen discos virtuales, claves privadas SSH ni capturas
de tráfico ajeno a los protocolos estudiados.
