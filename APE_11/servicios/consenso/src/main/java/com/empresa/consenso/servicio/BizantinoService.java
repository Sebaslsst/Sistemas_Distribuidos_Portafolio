package com.empresa.consenso.servicio;

import com.empresa.consenso.config.RabbitMQBizantinoConfig;
import com.empresa.consenso.modelo.*;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.amqp.rabbit.annotation.RabbitListener;
import org.springframework.amqp.rabbit.core.RabbitTemplate;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Service;

import java.util.*;

@Service
public class BizantinoService {

    private static final Logger log =
            LoggerFactory.getLogger(BizantinoService.class);

    private final BullyService bully;
    private final RabbitTemplate rabbit;

    private final Map<String, RondaVotacion> rondas =
            new HashMap<>();

    private final Set<String> votosEmitidos =
            new HashSet<>();

    private boolean bizantino = false;

    @Value("${consenso.nodo-id}")
    private int nodoId;

    @Value("${consenso.total-nodos}")
    private int totalNodos;

    public BizantinoService(
            BullyService bully,
            RabbitTemplate rabbit) {

        this.bully = bully;
        this.rabbit = rabbit;
    }

    public synchronized void configurar(boolean activo) {
        bizantino = activo;
        log.info("[BIZ-CONFIG] Nodo {} | Bizantino: {}",
                nodoId, activo);
    }

    public synchronized boolean isBizantino() {
        return bizantino;
    }

    public synchronized RondaVotacion iniciar(String transaccionId) {

        if (!bully.isCoordinador() || bully.isEnEleccion()) {
            throw new IllegalStateException(
                    "Solo el coordinador puede iniciar");
        }

        if (transaccionId == null || transaccionId.isBlank()) {
            throw new IllegalArgumentException(
                    "Transaccion obligatoria");
        }

        String id = UUID.randomUUID().toString();

        RondaVotacion ronda = new RondaVotacion(
                id, transaccionId, nodoId);

        rondas.put(id, ronda);

        log.info("[BIZ-INICIO] Ronda: {} | Transaccion: {}",
                id, transaccionId);

        for (int destino = 1; destino <= totalNodos; destino++) {
            if (destino != nodoId) {
                enviar("INICIO", ronda, destino, null);
            }
        }

        emitirVotos(ronda);

        return ronda;
    }

    private void enviar(
            String tipo,
            RondaVotacion ronda,
            int destino,
            Voto voto) {

        MensajeBizantino mensaje = new MensajeBizantino(
                tipo,
                ronda.getRondaId(),
                ronda.getTransaccionId(),
                ronda.getCoordinador(),
                nodoId,
                destino,
                voto
        );

        rabbit.convertAndSend(
                RabbitMQBizantinoConfig.EXCHANGE,
                "nodo." + destino,
                mensaje
        );
    }

    private void emitirVotos(RondaVotacion ronda) {

        if (!votosEmitidos.add(ronda.getRondaId())) {
            return;
        }

        ronda.registrarVoto(nodoId, Voto.SI);

        for (int destino = 1; destino <= totalNodos; destino++) {

            if (destino == nodoId) {
                continue;
            }

            Voto voto = bizantino && destino == 3
                    ? Voto.NO : Voto.SI;

            enviar("VOTO", ronda, destino, voto);

            log.info(
                    "[BIZ-ENVIO] Nodo {} -> Nodo {} | Voto: {} | Bizantino: {} | Ronda: {}",
                    nodoId, destino, voto, bizantino,
                    ronda.getRondaId());
        }

        evaluar(ronda);
    }

    @RabbitListener(queues = "#{colaBizantinoNodo.name}")
    public synchronized void recibir(MensajeBizantino mensaje) {

        if (mensaje.destino() != nodoId
                || mensaje.origen() < 1
                || mensaje.origen() > totalNodos
                || mensaje.rondaId() == null
                || mensaje.transaccionId() == null
                || mensaje.coordinador() != bully.getCoordinador()
                || bully.isEnEleccion()) {
            return;
        }

        boolean inicio = "INICIO".equals(mensaje.tipo());
        boolean voto = "VOTO".equals(mensaje.tipo());

        if (!inicio && !voto) {
            return;
        }

        if (inicio && mensaje.origen() != mensaje.coordinador()) {
            return;
        }

        if (voto && mensaje.voto() == null) {
            return;
        }

        RondaVotacion ronda = rondas.computeIfAbsent(
                mensaje.rondaId(),
                id -> new RondaVotacion(
                        id,
                        mensaje.transaccionId(),
                        mensaje.coordinador())
        );

        if (!ronda.getTransaccionId().equals(mensaje.transaccionId())
                || ronda.getCoordinador() != mensaje.coordinador()
                || ronda.getEstado() != EstadoVotacion.PENDIENTE) {
            return;
        }

        if (inicio) {
            emitirVotos(ronda);
        }

        if (voto && ronda.registrarVoto(
                mensaje.origen(), mensaje.voto())) {

            log.info(
                    "[BIZ-RECIBIDO] Nodo {} recibe de Nodo {} | Voto: {} | Ronda: {}",
                    nodoId, mensaje.origen(),
                    mensaje.voto(), mensaje.rondaId());

            evaluar(ronda);
        }
    }

    private void evaluar(RondaVotacion ronda) {

        if (ronda.totalVotos() != totalNodos
                || ronda.getEstado() != EstadoVotacion.PENDIENTE) {
            return;
        }

        long si = ronda.contarVotos(Voto.SI);
        long no = ronda.contarVotos(Voto.NO);
        int mayoria = totalNodos / 2 + 1;

        EstadoVotacion decision =
                si >= mayoria ? EstadoVotacion.APROBADA :
                no >= mayoria ? EstadoVotacion.RECHAZADA :
                EstadoVotacion.SIN_MAYORIA;

        ronda.setEstado(decision);

        log.info(
                "[BIZ-RESULTADO] Nodo {} | SI: {} | NO: {} | Decision: {} | Ronda: {}",
                nodoId, si, no, decision,
                ronda.getRondaId());
    }

    @Scheduled(fixedDelay = 1000)
    public synchronized void verificarTimeout() {

        for (RondaVotacion ronda : rondas.values()) {

            if (ronda.getEstado() == EstadoVotacion.PENDIENTE
                    && System.currentTimeMillis()
                    - ronda.getInicio() >= 10000) {

                ronda.setEstado(EstadoVotacion.INCOMPLETA);

                log.warn("[BIZ-TIMEOUT] Nodo {} | Ronda: {}",
                        nodoId, ronda.getRondaId());
            }
        }
    }

    public synchronized RondaVotacion consultar(String id) {
        return rondas.get(id);
    }

    public synchronized Map<String, RondaVotacion> consultarTodas() {
        return new TreeMap<>(rondas);
    }
}
