package com.empresa.consenso.servicio;

import com.empresa.consenso.config.RabbitMQConfig;
import com.empresa.consenso.modelo.MensajeEleccion;
import com.empresa.consenso.modelo.TipoMensaje;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.amqp.rabbit.core.RabbitTemplate;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;

@Service
public class MensajeriaService {

    private static final Logger log =
            LoggerFactory.getLogger(MensajeriaService.class);

    private final RabbitTemplate rabbitTemplate;

    @Value("${consenso.nodo-id}")
    private int nodoId;

    @Value("${consenso.total-nodos}")
    private int totalNodos;

    public MensajeriaService(RabbitTemplate rabbitTemplate) {
        this.rabbitTemplate = rabbitTemplate;
    }

    public void enviar(
            TipoMensaje tipo,
            int destino,
            String eleccionId) {

        MensajeEleccion mensaje = new MensajeEleccion(
                tipo,
                nodoId,
                destino,
                eleccionId,
                System.currentTimeMillis()
        );

        rabbitTemplate.convertAndSend(
                RabbitMQConfig.EXCHANGE,
                "nodo." + destino,
                mensaje
        );

        if (tipo != TipoMensaje.HEARTBEAT) {
            log.info("[ENVIO] {} | Nodo {} -> Nodo {} | Eleccion: {}",
                    tipo, nodoId, destino, eleccionId);
        }
    }

    public void difundir(
            TipoMensaje tipo,
            String eleccionId) {

        for (int destino = 1; destino <= totalNodos; destino++) {

            if (destino != nodoId) {
                enviar(tipo, destino, eleccionId);
            }
        }
    }
}
