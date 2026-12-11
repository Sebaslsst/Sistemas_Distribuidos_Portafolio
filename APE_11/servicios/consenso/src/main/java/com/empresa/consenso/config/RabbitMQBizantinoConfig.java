package com.empresa.consenso.config;

import org.springframework.amqp.core.*;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

@Configuration
public class RabbitMQBizantinoConfig {

    public static final String EXCHANGE = "ape11.bizantino.exchange";

    @Value("${consenso.nodo-id}")
    private int nodoId;

    @Bean
    public DirectExchange bizantinoExchange() {
        return new DirectExchange(EXCHANGE, true, false);
    }

    @Bean
    public Queue colaBizantinoNodo() {
        return QueueBuilder
                .nonDurable("ape11.bizantino.nodo." + nodoId)
                .withArgument("x-message-ttl", 30000)
                .build();
    }

    @Bean
    public Binding bindingBizantinoNodo(
            @Qualifier("colaBizantinoNodo") Queue cola,
            @Qualifier("bizantinoExchange") DirectExchange exchange) {

        return BindingBuilder.bind(cola)
                .to(exchange)
                .with("nodo." + nodoId);
    }
}
