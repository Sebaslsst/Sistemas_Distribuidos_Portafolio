package com.empresa.consenso.servicio;

import com.empresa.consenso.modelo.MensajeEleccion;
import com.empresa.consenso.modelo.TipoMensaje;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.amqp.rabbit.annotation.RabbitListener;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Service;

import java.util.UUID;

@Service
public class BullyService {

    private static final Logger log =
            LoggerFactory.getLogger(BullyService.class);

    private final MensajeriaService mensajeria;

    @Value("${consenso.nodo-id}")
    private int nodoId;

    @Value("${consenso.total-nodos}")
    private int totalNodos;

    @Value("${consenso.timeout-eleccion-ms}")
    private long timeoutEleccion;

    @Value("${consenso.timeout-coordinador-ms}")
    private long timeoutCoordinador;

    private int coordinador = -1;
    private boolean enEleccion = false;
    private boolean recibioOk = false;
    private String eleccionId;
    private long inicioEleccion;
    private long ultimoHeartbeat;

    public BullyService(MensajeriaService mensajeria) {
        this.mensajeria = mensajeria;
    }

    public synchronized void iniciarEleccion() {

        if (enEleccion) {
            return;
        }

        coordinador = -1;
        enEleccion = true;
        recibioOk = false;
        eleccionId = UUID.randomUUID().toString();
        inicioEleccion = System.currentTimeMillis();

        log.info("[ELECCION] Nodo {} inicia una eleccion", nodoId);

        for (int i = nodoId + 1; i <= totalNodos; i++) {
            mensajeria.enviar(TipoMensaje.ELECTION, i, eleccionId);
        }

        if (nodoId == totalNodos) {
            proclamarCoordinador();
        }
    }

    private void proclamarCoordinador() {

        coordinador = nodoId;
        enEleccion = false;
        ultimoHeartbeat = System.currentTimeMillis();

        log.info("[COORDINADOR] Nodo {} elegido como coordinador",
                nodoId);

        mensajeria.difundir(
                TipoMensaje.COORDINATOR, eleccionId);
    }

    @RabbitListener(queues = "#{colaNodo.name}")
    public synchronized void recibir(MensajeEleccion mensaje) {

        if (mensaje.destino() != nodoId) {
            return;
        }

        switch (mensaje.tipo()) {

            case ELECTION -> {
                if (mensaje.origen() < nodoId) {

                    mensajeria.enviar(
                            TipoMensaje.OK,
                            mensaje.origen(),
                            mensaje.eleccionId());

                    if (coordinador == nodoId) {
                        mensajeria.enviar(
                                TipoMensaje.COORDINATOR,
                                mensaje.origen(),
                                eleccionId);
                    } else {
                        iniciarEleccion();
                    }
                }
            }

            case OK -> {
                if (enEleccion
                        && mensaje.origen() > nodoId
                        && mensaje.eleccionId().equals(eleccionId)) {

                    recibioOk = true;

                    log.info("[OK] Nodo {} recibe respuesta del Nodo {}",
                            nodoId, mensaje.origen());
                }
            }

            case COORDINATOR, HEARTBEAT -> {

                if (mensaje.origen() < nodoId) {
                    iniciarEleccion();
                    return;
                }

                if (coordinador != mensaje.origen()) {
                    log.info("[COORDINADOR] Nodo {} reconoce al Nodo {}",
                            nodoId, mensaje.origen());
                }

                coordinador = mensaje.origen();
                enEleccion = false;
                ultimoHeartbeat = System.currentTimeMillis();
            }
        }
    }

    @Scheduled(initialDelay = 5000, fixedDelay = 1000)
    public synchronized void verificarEleccion() {

        long ahora = System.currentTimeMillis();

        if (enEleccion) {

            long transcurrido = ahora - inicioEleccion;

            if (!recibioOk && transcurrido >= timeoutEleccion) {
                proclamarCoordinador();
            } else if (recibioOk
                    && transcurrido >= timeoutCoordinador) {

                enEleccion = false;
                iniciarEleccion();
            }

        } else if (coordinador == -1
                || (coordinador != nodoId
                && ahora - ultimoHeartbeat >= timeoutCoordinador)) {

            iniciarEleccion();
        }
    }

    @Scheduled(initialDelay = 6000,
               fixedDelayString = "${consenso.heartbeat-ms}")
    public synchronized void enviarHeartbeat() {

        if (coordinador == nodoId && !enEleccion) {
            mensajeria.difundir(
                    TipoMensaje.HEARTBEAT, eleccionId);
        }
    }

    public int getNodoId() {
        return nodoId;
    }

    public synchronized int getCoordinador() {
        return coordinador;
    }

    public synchronized boolean isEnEleccion() {
        return enEleccion;
    }

    public synchronized boolean isCoordinador() {
        return coordinador == nodoId;
    }
}
