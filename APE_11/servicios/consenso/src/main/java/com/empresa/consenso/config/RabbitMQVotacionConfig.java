package com.empresa.consenso.config;

import org.springframework.amqp.core.*;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

@Configuration
public class RabbitMQVotacionConfig {

    public static final String EXCHANGE =
            "ape11.votacion.exchange";

    @Value("${consenso.nodo-id}")
    private int nodoId;

    @Bean
    public DirectExchange votacionExchange() {
        return new DirectExchange(EXCHANGE, true, false);
    }

    @Bean
    public Queue colaVotacionNodo() {
        return QueueBuilder
                .nonDurable("ape11.votacion.nodo." + nodoId)
                .withArgument("x-message-ttl", 30000)
                .build();
    }

    @Bean
    public Binding bindingVotacionNodo(
            @Qualifier("colaVotacionNodo") Queue cola,
            @Qualifier("votacionExchange") DirectExchange exchange) {

        return BindingBuilder
                .bind(cola)
                .to(exchange)
                .with("nodo." + nodoId);
    }
}
