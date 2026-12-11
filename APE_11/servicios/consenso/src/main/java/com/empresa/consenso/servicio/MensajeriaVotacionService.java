package com.empresa.consenso.servicio;

import com.empresa.consenso.config.RabbitMQVotacionConfig;
import com.empresa.consenso.modelo.*;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.amqp.rabbit.core.RabbitTemplate;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;

@Service
public class MensajeriaVotacionService {

    private static final Logger log =
            LoggerFactory.getLogger(MensajeriaVotacionService.class);

    private final RabbitTemplate rabbitTemplate;

    @Value("${consenso.nodo-id}")
    private int nodoId;

    @Value("${consenso.total-nodos}")
    private int totalNodos;

    public MensajeriaVotacionService(RabbitTemplate rabbitTemplate) {
        this.rabbitTemplate = rabbitTemplate;
    }

    public void enviar(
            TipoMensajeVotacion tipo,
            String rondaId,
            String transaccionId,
            int destino,
            Voto voto,
            EstadoVotacion decision) {

        MensajeVotacion mensaje = new MensajeVotacion(
                tipo,
                rondaId,
                transaccionId,
                nodoId,
                destino,
                voto,
                decision,
                System.currentTimeMillis()
        );

        rabbitTemplate.convertAndSend(
                RabbitMQVotacionConfig.EXCHANGE,
                "nodo." + destino,
                mensaje
        );

        log.info(
                "[VOTACION-ENVIO] {} | Nodo {} -> Nodo {} | Ronda: {} | Voto: {} | Decision: {}",
                tipo, nodoId, destino, rondaId, voto, decision
        );
    }

    public void difundir(
            TipoMensajeVotacion tipo,
            String rondaId,
            String transaccionId,
            Voto voto,
            EstadoVotacion decision) {

        for (int destino = 1; destino <= totalNodos; destino++) {
            if (destino != nodoId) {
                enviar(
                        tipo,
                        rondaId,
                        transaccionId,
                        destino,
                        voto,
                        decision
                );
            }
        }
    }
}
