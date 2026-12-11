package com.empresa.consenso.config;

import org.springframework.amqp.core.*;
import org.springframework.amqp.support.converter.Jackson2JsonMessageConverter;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

@Configuration
public class RabbitMQConfig {

    public static final String EXCHANGE = "ape11.bully.exchange";

    @Value("${consenso.nodo-id}")
    private int nodoId;

    @Bean
    public DirectExchange bullyExchange() {
        return new DirectExchange(EXCHANGE, true, false);
    }

    @Bean
    public Queue colaNodo() {
        return QueueBuilder
                .nonDurable("ape11.bully.nodo." + nodoId)
                .withArgument("x-message-ttl", 10000)
                .build();
    }

    @Bean
    public Binding bindingNodo(
            @Qualifier("colaNodo") Queue colaNodo,
            @Qualifier("bullyExchange") DirectExchange bullyExchange) {

        return BindingBuilder
                .bind(colaNodo)
                .to(bullyExchange)
                .with("nodo." + nodoId);
    }

    @Bean
    public Jackson2JsonMessageConverter messageConverter() {
        return new Jackson2JsonMessageConverter();
    }
}
