# APE 11 - Tolerancia a Fallas Bizantinas

## Descripcion

Practica academica de Sistemas Distribuidos de la
Universidad Nacional de Loja.

Se utiliza como escenario base un sistema distribuido
de reservas de vuelos desarrollado durante la primera unidad.

Proyecto base:
https://github.com/IsaacCartuche/Sistemas_Distribuidos_ABP_U1

Se incorporo un microservicio independiente de consenso
con cuatro nodos ejecutados mediante Docker.

## Tecnologias

- Java 17
- Spring Boot
- RabbitMQ
- PostgreSQL
- Docker y Docker Compose
- Python 3

## Partes desarrolladas

1. Recuperacion del escenario y eleccion mediante Bully.
2. Implementacion de votacion distribuida por mayoria.
3. Simulacion de comportamientos bizantinos.
4. Evaluacion comparativa de tolerancia a fallos.

## Estructura

- servicios/consenso/: implementacion de la practica.
- servicios/: microservicios del proyecto base.
- frontend/: interfaz del sistema original.
- gateway/: API Gateway.
- infra/: configuracion de infraestructura.
- scripts/: automatizacion de experimentos.
- evidencias/: resultados y registros experimentales.
- docker-compose.bully.yml: configuracion de los cuatro nodos.

## Requisitos

- Docker.
- Docker Compose.
- Python 3.
- curl.

## Ejecucion

Crear un archivo .env a partir de .env.example y
configurar las credenciales locales de los servicios.

Construir e iniciar el sistema:

    docker compose -p ape11 -f docker-compose.yml -f docker-compose.bully.yml --profile all --profile bully up -d --build

Consultar el coordinador:

    curl http://localhost:8104/api/consenso/estado

Ejecutar los experimentos:

    python3 scripts/pruebas_bizantinas.py

Detener el sistema:

    docker compose -p ape11 -f docker-compose.yml -f docker-compose.bully.yml --profile all --profile bully stop

## Resultados experimentales

| Nodos bizantinos | Rondas | Acuerdos entre honestos |
|---|---|---|
| 0 | 3 | 3 |
| 1 | 3 | 3 |
| 2 | 3 | 0 |

Los resultados ilustran la condicion N >= 3f + 1
bajo las condiciones teoricas correspondientes.

La implementacion utiliza votacion por mayoria local
con inyeccion de fallas bizantinas. No constituye un
protocolo BFT formal ni modifica transacciones reales.

## Autor

Leonardo Sebastian Sanchez Torres

Carrera de Computacion

Universidad Nacional de Loja
