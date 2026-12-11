package com.empresa.consenso.servicio;

import com.empresa.consenso.modelo.*;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.amqp.rabbit.annotation.RabbitListener;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Service;

import java.util.Map;
import java.util.TreeMap;
import java.util.HashMap;
import java.util.UUID;

@Service
public class VotacionService {

    private static final Logger log =
            LoggerFactory.getLogger(VotacionService.class);

    private final BullyService bully;
    private final MensajeriaVotacionService mensajeria;

    private final Map<String, RondaVotacion> rondas =
            new HashMap<>();

    private final Map<String, Voto> votosEmitidos =
            new HashMap<>();

    @Value("${consenso.nodo-id}")
    private int nodoId;

    @Value("${consenso.total-nodos}")
    private int totalNodos;

    @Value("${consenso.voto-local}")
    private Voto votoLocal;

    @Value("${consenso.timeout-votacion-ms}")
    private long timeoutVotacion;

    public VotacionService(
            BullyService bully,
            MensajeriaVotacionService mensajeria) {

        this.bully = bully;
        this.mensajeria = mensajeria;
    }

    public synchronized RondaVotacion iniciarVotacion(
            String transaccionId) {

        if (!bully.isCoordinador() || bully.isEnEleccion()) {
            throw new IllegalStateException(
                    "Solo el coordinador activo puede iniciar una votacion");
        }

        if (transaccionId == null || transaccionId.isBlank()) {
            throw new IllegalArgumentException(
                    "Identificador de transaccion obligatorio");
        }

        String rondaId = UUID.randomUUID().toString();

        RondaVotacion ronda = new RondaVotacion(
                rondaId, transaccionId, nodoId);

        rondas.put(rondaId, ronda);

        ronda.registrarVoto(nodoId, votoLocal);
        votosEmitidos.put(rondaId, votoLocal);

        log.info(
                "[VOTACION-INICIO] Ronda: {} | Transaccion: {} | Coordinador: {}",
                rondaId, transaccionId, nodoId);

        log.info(
                "[VOTO-LOCAL] Nodo {} | Voto: {} | Ronda: {}",
                nodoId, votoLocal, rondaId);

        mensajeria.difundir(
                TipoMensajeVotacion.SOLICITUD_VOTO,
                rondaId,
                transaccionId,
                null,
                null
        );

        evaluarRonda(ronda);

        return ronda;
    }

    @RabbitListener(queues = "#{colaVotacionNodo.name}")
    public synchronized void recibir(MensajeVotacion mensaje) {

        if (mensaje.destino() != nodoId
                || mensaje.origen() < 1
                || mensaje.origen() > totalNodos
                || mensaje.rondaId() == null
                || mensaje.transaccionId() == null
                || mensaje.tipo() == null) {
            return;
        }

        switch (mensaje.tipo()) {

            case SOLICITUD_VOTO -> recibirSolicitud(mensaje);

            case RESPUESTA_VOTO -> recibirVoto(mensaje);

            case DECISION -> recibirDecision(mensaje);
        }
    }

    private void recibirSolicitud(MensajeVotacion mensaje) {

        if (mensaje.origen() != bully.getCoordinador()
                || bully.isEnEleccion()) {
            return;
        }

        RondaVotacion ronda = rondas.computeIfAbsent(
                mensaje.rondaId(),
                id -> new RondaVotacion(
                        id,
                        mensaje.transaccionId(),
                        mensaje.origen())
        );

        if (!ronda.getTransaccionId().equals(
                mensaje.transaccionId())
                || ronda.getCoordinador() != mensaje.origen()
                || ronda.getEstado() != EstadoVotacion.PENDIENTE) {
            return;
        }

        Voto voto = votosEmitidos.computeIfAbsent(
                mensaje.rondaId(), id -> votoLocal);

        ronda.registrarVoto(nodoId, voto);

        log.info(
                "[VOTO-EMITIDO] Nodo {} | Voto: {} | Ronda: {}",
                nodoId, voto, mensaje.rondaId());

        mensajeria.enviar(
                TipoMensajeVotacion.RESPUESTA_VOTO,
                mensaje.rondaId(),
                mensaje.transaccionId(),
                mensaje.origen(),
                voto,
                null
        );
    }

    private void recibirVoto(MensajeVotacion mensaje) {

        if (!bully.isCoordinador() || bully.isEnEleccion()) {
            return;
        }

        RondaVotacion ronda = rondas.get(mensaje.rondaId());

        if (ronda == null
                || ronda.getCoordinador() != nodoId
                || !ronda.getTransaccionId().equals(
                        mensaje.transaccionId())) {
            return;
        }

        if (ronda.registrarVoto(
                mensaje.origen(), mensaje.voto())) {

            log.info(
                    "[VOTO-RECIBIDO] Nodo {} | Voto: {} | Ronda: {} | Total: {}/{}",
                    mensaje.origen(),
                    mensaje.voto(),
                    mensaje.rondaId(),
                    ronda.totalVotos(),
                    totalNodos);

            evaluarRonda(ronda);
        }
    }

    private void evaluarRonda(RondaVotacion ronda) {

        if (ronda.getEstado() != EstadoVotacion.PENDIENTE
                || ronda.totalVotos() != totalNodos) {
            return;
        }

        long votosSi = ronda.contarVotos(Voto.SI);
        long votosNo = ronda.contarVotos(Voto.NO);

        int mayoria = totalNodos / 2 + 1;

        EstadoVotacion decision;

        if (votosSi >= mayoria) {
            decision = EstadoVotacion.APROBADA;
        } else if (votosNo >= mayoria) {
            decision = EstadoVotacion.RECHAZADA;
        } else {
            decision = EstadoVotacion.SIN_MAYORIA;
        }

        finalizarRonda(ronda, decision);
    }

    private void finalizarRonda(
            RondaVotacion ronda,
            EstadoVotacion decision) {

        if (ronda.getEstado() != EstadoVotacion.PENDIENTE) {
            return;
        }

        ronda.setEstado(decision);

        log.info(
                "[VOTACION-RESULTADO] Ronda: {} | SI: {} | NO: {} | Decision: {}",
                ronda.getRondaId(),
                ronda.contarVotos(Voto.SI),
                ronda.contarVotos(Voto.NO),
                decision);

        mensajeria.difundir(
                TipoMensajeVotacion.DECISION,
                ronda.getRondaId(),
                ronda.getTransaccionId(),
                null,
                decision
        );
    }

    private void recibirDecision(MensajeVotacion mensaje) {

        RondaVotacion ronda = rondas.get(mensaje.rondaId());

        if (ronda == null
                || mensaje.origen() != ronda.getCoordinador()
                || mensaje.origen() != bully.getCoordinador()
                || !ronda.getTransaccionId().equals(
                        mensaje.transaccionId())
                || mensaje.decision() == null
                || mensaje.decision() == EstadoVotacion.PENDIENTE) {
            return;
        }

        ronda.setEstado(mensaje.decision());

        log.info(
                "[DECISION-RECIBIDA] Nodo {} | Ronda: {} | Decision: {}",
                nodoId,
                mensaje.rondaId(),
                ronda.getEstado());
    }

    @Scheduled(fixedDelay = 1000)
    public synchronized void verificarTimeout() {

        long ahora = System.currentTimeMillis();

        for (RondaVotacion ronda : rondas.values()) {

            if (ronda.getEstado() != EstadoVotacion.PENDIENTE) {
                continue;
            }

            if (ahora - ronda.getInicio() >= timeoutVotacion) {

                if (ronda.getCoordinador() == nodoId
                        && bully.isCoordinador()
                        && !bully.isEnEleccion()) {

                    finalizarRonda(
                            ronda, EstadoVotacion.INCOMPLETA);

                } else if (ronda.getCoordinador() == nodoId
                        || ahora - ronda.getInicio()
                                >= timeoutVotacion + 5000) {

                    ronda.setEstado(
                            EstadoVotacion.INCOMPLETA);
                }
            }
        }
    }

    public synchronized RondaVotacion consultarRonda(
            String rondaId) {

        return rondas.get(rondaId);
    }

    public synchronized Map<String, RondaVotacion> consultarRondas() {

        return new TreeMap<>(rondas);
    }

    public synchronized Voto getVotoLocal() {
        return votoLocal;
    }

    public synchronized void setVotoLocal(Voto voto) {

        if (voto == null) {
            throw new IllegalArgumentException("Voto obligatorio");
        }

        this.votoLocal = voto;

        log.info(
                "[CONFIG-VOTO] Nodo {} | Nuevo voto: {}",
                nodoId, voto);
    }
}
