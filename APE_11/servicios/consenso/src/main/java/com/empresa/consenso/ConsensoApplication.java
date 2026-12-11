package com.empresa.consenso;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.scheduling.annotation.EnableScheduling;

@SpringBootApplication
@EnableScheduling
public class ConsensoApplication {

    public static void main(String[] args) {
        SpringApplication.run(ConsensoApplication.class, args);
    }
}
