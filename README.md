
# Portafolio de Sistemas Distribuidos

Repositorio académico de las prácticas desarrolladas en la asignatura de **Sistemas Distribuidos**, correspondiente al sexto ciclo de la carrera de Computación de la Universidad Nacional de Loja.

Las actividades abarcan comunicación cliente-servidor, concurrencia, comunicación entre procesos, arquitectura distribuida, mensajería asíncrona y desarrollo de servicios utilizando Python, Java, Spring Boot, MQTT y RabbitMQ.

## Informes académicos

Los informes correspondientes a las 11 prácticas de Aprendizaje Práctico Experimental (APE) se encuentran disponibles en formato PDF dentro de este repositorio.

[Consultar todos los informes académicos](Informes/)

## Prácticas desarrolladas

### APE 1 - Investigación teórica

Actividad de investigación correspondiente a la asignatura de Sistemas Distribuidos.

**Nota:** Esta práctica es de carácter teórico y documental, por lo que no requiere código fuente ni instrucciones de ejecución.

[Consultar informe PDF](Informes/S%C3%A1nchez_Leonardo_APE1.pdf)

### APE 2 - Comunicación cliente-servidor

Implementación de mecanismos de comunicación entre un cliente y un servidor mediante programas desarrollados en Python y Java.

El proyecto contiene:

- `Cliente/cliente.py`: implementación del cliente.
- `Servidor/servidor.py`: implementación del servidor.
- `Comunicacion/`: archivos utilizados para el intercambio de información.
- `Practica2.java`: programa desarrollado en Java.

**Tecnologías:** Python y Java.

[Instrucciones de ejecución](APE_2/README_APE2.md)

[Consultar informe PDF](Informes/S%C3%A1nchez_Leonardo_APE2.pdf)

### APE 3 - Concurrencia y sincronización

Implementación de cinco ejercicios de concurrencia mediante microservicios independientes con Spring Boot y una interfaz web desarrollada con Vite.

- **Ejercicio 1:** semáforo contador para controlar el acceso de vehículos a un estacionamiento.
- **Ejercicio 2:** mutex justo para proteger operaciones bancarias concurrentes.
- **Ejercicio 3:** problema productor-consumidor utilizando `LinkedBlockingQueue` y semáforos.
- **Ejercicio 4:** control del acceso a un puente mediante `ReentrantLock` y `Condition`.
- **Ejercicio 5:** coordinación de tareas mediante semáforos encadenados.

**Tecnologías:** Java 25, Spring Boot, Maven, JavaScript y Vite.

[Instrucciones de ejecución](APE_3/README_APE3.md)

[Consultar informe PDF](Informes/S%C3%A1nchez_Leonardo_APE3.pdf)

### APE 4 - Arquitectura distribuida e IPC

Desarrollo de un sistema distribuido compuesto por clientes, servidores y un gateway de comunicación.

El proyecto incluye:

- `cliente_system/`: implementación del cliente.
- `servidores-system/`: servidores y procesos de trabajo.
- `gateway-system/`: componentes de intermediación y agente de IA.
- `ipc_system/`: mecanismos de comunicación entre procesos.
- `main.py`: archivo principal del proyecto.
- `requirements.txt`: dependencias de Python.

**Tecnologías:** Python, comunicación IPC y arquitectura cliente-servidor.

[Instrucciones de ejecución](APE_4/README_APE4.md)

[Consultar informe PDF](Informes/S%C3%A1nchez_Leonardo_APE4.pdf)

### APE 5 - Mensajería distribuida con MQTT y RabbitMQ

Implementación de un sistema de simulación de sensores IoT para el monitoreo de una flota vehicular.

- Simulación de datos GPS, temperatura y combustible.
- Publicación y suscripción de mensajes mediante MQTT.
- Configuración del broker Mosquitto.
- Integración de MQTT con RabbitMQ mediante un servicio puente.
- Almacenamiento de telemetría mediante SQLite.
- Scripts de pruebas y verificación de resultados.

**Tecnologías:** Python, MQTT, Mosquitto, RabbitMQ, Docker y SQLite.

[Instrucciones de ejecución](APE_5/README.md)

[Consultar informe PDF](Informes/S%C3%A1nchez_Leonardo_APE5.pdf)

### APE 6 - Microservicios con RabbitMQ y Spring Boot

Implementación de componentes para recibir y procesar mensajes de telemetría vehicular mediante RabbitMQ y Spring Boot.

- Configuración de un exchange Direct y colas durables.
- Implementación de consumidores GPS mediante `@RabbitListener`.
- Procesamiento de alertas de temperatura y combustible.
- Reenvío de mensajes hacia una cola de notificaciones.
- Almacenamiento de registros GPS mediante Spring Data JPA y H2.
- Exposición de endpoints REST para consultar información de la flota.

**Tecnologías:** Java, Spring Boot, Spring AMQP, RabbitMQ, Maven, Docker y H2.

[Instrucciones de ejecución](APE_6/README_APE6.md)

[Consultar informe PDF](Informes/S%C3%A1nchez_Leonardo_APE6.pdf)

### APE 7 - Investigación teórica

Actividad de investigación relacionada con los sistemas distribuidos.

**Nota:** Esta práctica es de carácter teórico y documental, por lo que no requiere código fuente ni instrucciones de ejecución.

[Consultar informe PDF](Informes/S%C3%A1nchez_Leonardo_APE7.pdf)

### APE 8 - Sincronización de relojes distribuidos

Implementación experimental de los algoritmos de Cristian, Berkeley, Lamport y relojes vectoriales sobre cinco máquinas virtuales Debian.

- Sincronización física mediante TCP y UDP.
- Ordenamiento causal de eventos.
- Identificación de eventos concurrentes.
- Captura y análisis de tráfico de red.
- Comparación de latencias RTT.

**Tecnologías:** Python, VirtualBox, TCP, UDP, Wireshark y TShark.

[Instrucciones de ejecución](APE_8/README.md)

[Consultar informe PDF](Informes/S%C3%A1nchez_Leonardo_APE8.pdf)

### APE 9 - Exclusión mutua distribuida

Implementación y comparación de algoritmos de exclusión mutua distribuida.

[Instrucciones de ejecución](APE_9/README.md)

[Consultar informe PDF](Informes/S%C3%A1nchez_Leonardo_APE9.pdf)

### APE 10 - Algoritmo de elección Bully

Simulación de la elección de un coordinador ante fallas en un sistema distribuido.

- Detección de fallas del coordinador.
- Intercambio de mensajes ELECTION, OK y COORDINATOR.
- Pruebas con 5, 10, 15 y 20 procesos.
- Medición de mensajes y tiempo de convergencia.

**Tecnologías:** Java.

[Instrucciones de ejecución](APE_10/README.md)

[Consultar informe PDF](Informes/S%C3%A1nchez_Leonardo_APE10.pdf)

### APE 11 - Tolerancia a fallas bizantinas

- Elección de coordinador mediante Bully.
- Votación distribuida entre cuatro nodos.
- Simulación de nodos bizantinos.
- Análisis de nueve rondas experimentales.
- Evaluación de la condición N >= 3f + 1.

**Tecnologías:** Java, Spring Boot, RabbitMQ, PostgreSQL, Docker y Python.

[Instrucciones de ejecución](APE_11/README.md)

[Consultar informe PDF](Informes/S%C3%A1nchez_Leonardo_APE11.pdf)

## Estructura del repositorio

```text
Sistemas_Distribuidos_Portafolio/
├── APE_2/
├── APE_3/
├── APE_4/
├── APE_5/
├── APE_6/
├── APE_8/
├── APE_9/
├── APE_10/
├── APE_11/
├── Informes/
│   └── Informes PDF de las APE 1 a 11
└── README.md
```

Las carpetas de las prácticas contienen el código fuente, los archivos de configuración y, cuando corresponde, las evidencias e instrucciones de ejecución.

Las APE 1 y 7 corresponden a investigaciones teóricas, por lo que sus entregables se encuentran únicamente en la carpeta de informes académicos.

## Tecnologías utilizadas

- **Lenguajes:** Python, Java y JavaScript.
- **Frameworks:** Spring Boot y Spring Data JPA.
- **Mensajería:** MQTT, AMQP, Mosquitto y RabbitMQ.
- **Infraestructura:** Docker y Docker Compose.
- **Bases de datos:** SQLite y H2.
- **Comunicación:** IPC, HTTP, API REST y arquitectura cliente-servidor.
- **Herramientas:** Maven, Git, GitHub y Vite.

## Objetivo del portafolio

Documentar las actividades práctico-experimentales desarrolladas durante la asignatura de Sistemas Distribuidos, aplicando conceptos de concurrencia, sincronización, comunicación entre procesos e integración de servicios.

## Autor

**Leonardo Sebastian Sánchez Torres**  
Carrera de Computación  
Universidad Nacional de Loja

## Uso académico

Este repositorio contiene proyectos desarrollados con fines académicos. Algunas actividades corresponden a trabajos grupales y otras a implementaciones individuales.

El código y los archivos de configuración se encuentran organizados por práctica para facilitar su revisión y ejecución.

