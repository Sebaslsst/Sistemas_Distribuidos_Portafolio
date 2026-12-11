package com.empresa.consenso.controlador;

import com.empresa.consenso.servicio.BullyService;

import org.springframework.web.bind.annotation.*;

import java.util.Map;

@RestController
@RequestMapping("/api/consenso")
public class ConsensoController {

    private final BullyService bullyService;

    public ConsensoController(BullyService bullyService) {
        this.bullyService = bullyService;
    }

    @GetMapping("/estado")
    public Map<String, Object> estado() {

        return Map.of(
                "nodo", bullyService.getNodoId(),
                "coordinador", bullyService.getCoordinador(),
                "esCoordinador", bullyService.isCoordinador(),
                "enEleccion", bullyService.isEnEleccion(),
                "algoritmo", "Bully"
        );
    }
}
