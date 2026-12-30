# APE 5 - Mensajería distribuida con MQTT y RabbitMQ

Implementación de un sistema de monitoreo de flotas vehiculares mediante sensores IoT simulados. El proyecto utiliza MQTT para transmitir datos de telemetría, RabbitMQ para distribuir mensajes y SQLite para almacenar la información.

## Tecnologías

- Python 3.10 o superior
- MQTT y Eclipse Mosquitto
- RabbitMQ (AMQP)
- Docker y Docker Compose
- SQLite
- paho-mqtt y pika

## Componentes del proyecto

- `simulador_sensores.py`: simula datos GPS, temperatura y combustible de tres vehículos.
- `suscriptor_sqlite.py`: recibe mensajes MQTT y almacena la telemetría en SQLite.
- `mqtt_rabbitmq_bridge.py`: conecta MQTT con RabbitMQ y distribuye mensajes.
- `prueba_alertas.py`: genera mensajes de prueba.
- `verificar_resultados.py`: permite consultar los registros almacenados.
- `docker-compose.yml`: configura Mosquitto y RabbitMQ.

## Ejecución

### 1. Instalar dependencias

Desde la carpeta `APE_5`:

```bash
python3 -m pip install -r requirements.txt
```

### 2. Iniciar Mosquitto y RabbitMQ

```bash
docker compose up -d
```

Verificar los contenedores:

```bash
docker compose ps
```

### 3. Ejecutar los servicios

Abrir tres terminales independientes desde `APE_5`.

**Terminal 1 - Suscriptor MQTT y SQLite:**

```bash
python3 suscriptor_sqlite.py
```

**Terminal 2 - Puente MQTT-RabbitMQ:**

```bash
python3 mqtt_rabbitmq_bridge.py
```

**Terminal 3 - Simulador de sensores:**

```bash
python3 simulador_sensores.py --rondas 2
```

Cada ronda publica nueve mensajes, correspondientes a tres sensores de cada uno de los tres vehículos.

El simulador espera cinco segundos después de cada vehículo. Para realizar pruebas rápidas sin esta pausa:

```bash
python3 simulador_sensores.py --rondas 2 --pausa-vehiculo 0
```

### 4. Verificar los resultados

En otra terminal:

```bash
python3 verificar_resultados.py
```

La base de datos `telemetria.db` contiene las siguientes tablas:

- `gps_data`: registros de ubicación y velocidad.
- `temp_data`: registros de temperatura.
- `fuel_data`: registros del nivel de combustible.

Se almacenan tanto los valores normales como aquellos que generan alertas.

### Prueba controlada de alertas

Con el suscriptor MQTT y el puente MQTT-RabbitMQ activos, ejecutar:

```bash
python3 prueba_alertas.py
```

La prueba publica los siguientes valores:

- GPS con velocidad de 42.
- Temperatura de 7 °C.
- Nivel de combustible de 15 %.

El mensaje GPS se dirige a su cola de telemetría, mientras que la temperatura y el combustible generan sus respectivas alertas.

### 5. Acceder a RabbitMQ

Abrir en el navegador:

http://localhost:15672

Credenciales predeterminadas del proyecto:

- Usuario: `guest`
- Contraseña: `guest`

Desde la interfaz de administración se pueden verificar las siguientes colas duraderas:

| Cola | Mensajes recibidos |
|---|---|
| `cola.gps.telemetria` | Todos los mensajes GPS |
| `cola.alertas.temperatura` | Temperaturas superiores a 4 °C |
| `cola.combustible.nivel` | Niveles de combustible inferiores al 20 % |

Los mensajes GPS se reenvían a RabbitMQ, mientras que los mensajes de temperatura y combustible se reenvían cuando superan los umbrales de alerta establecidos.

## Resultado esperado

- Publicación de datos simulados de tres vehículos.
- Recepción de mensajes mediante MQTT.
- Almacenamiento de telemetría en SQLite.
- Transferencia de mensajes desde MQTT hacia RabbitMQ.
- Generación de alertas por temperatura superior a 4 °C y combustible inferior al 20 %.
- Verificación de los registros y las colas de mensajería.

## Detener los servicios

Finalizar los programas Python mediante `Ctrl + C` en sus respectivas terminales. Posteriormente, ejecutar:

```bash
docker compose down
```

## Respuestas de control

1. **MQTT vs AMQP:** MQTT es un protocolo ligero basado en publish/subscribe, ideal para dispositivos IoT con poco ancho de banda y recursos limitados. AMQP ofrece mensajería empresarial con exchanges, colas, bindings, confirmaciones y persistencia. Aquí MQTT recibe telemetría de los vehículos y RabbitMQ distribuye mensajes seleccionados.
2. **Topics vs colas:** la jerarquía de topics permite filtrar publicaciones con comodines como `flota/#` y `flota/+/gps`. Las colas almacenan mensajes para consumidores; exchanges y bindings definen cómo se enrutan hacia esas colas.
3. **QoS 0 / 1 / 2:** QoS 0 entrega como máximo una vez, QoS 1 al menos una vez y puede duplicar, y QoS 2 exactamente una vez con mayor costo. Esta práctica utiliza QoS 1 para favorecer la entrega de la telemetría, admitiendo posibles duplicados.

## Evidencias sugeridas

1. Suscripción MQTT mostrando los topics de los tres vehículos.
2. Salida de `verificar_resultados.py` con las tres tablas y alertas.
3. Consola del suscriptor mostrando alertas de 7 °C y 15 %.
4. Panel de RabbitMQ mostrando las tres colas con mensajes.

## Propósito académico

Comprender la comunicación asíncrona entre componentes distribuidos mediante MQTT y AMQP, integrando simulación de sensores, procesamiento de mensajes y almacenamiento de información.
