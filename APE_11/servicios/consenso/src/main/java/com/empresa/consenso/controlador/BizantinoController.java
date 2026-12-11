package com.empresa.consenso.controlador;

import com.empresa.consenso.servicio.BizantinoService;
import com.empresa.consenso.servicio.BullyService;
import com.empresa.consenso.modelo.RondaVotacion;

import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.Map;

@RestController
@RequestMapping("/api/bizantino")
public class BizantinoController {

    private final BizantinoService servicio;
    private final BullyService bully;

    public BizantinoController(
            BizantinoService servicio,
            BullyService bully) {

        this.servicio = servicio;
        this.bully = bully;
    }

    public record Configuracion(boolean activo) {}

    public record Solicitud(String transaccionId) {}

    @PutMapping("/configurar")
    public Map<String, Object> configurar(
            @RequestBody Configuracion config) {

        servicio.configurar(config.activo());
        return estado();
    }

    @GetMapping("/estado")
    public Map<String, Object> estado() {

        return Map.of(
                "nodo", bully.getNodoId(),
                "coordinador", bully.getCoordinador(),
                "bizantino", servicio.isBizantino()
        );
    }

    @PostMapping("/iniciar")
    public ResponseEntity<?> iniciar(
            @RequestBody Solicitud solicitud) {

        try {
            return ResponseEntity.accepted().body(
                    servicio.iniciar(solicitud.transaccionId()));

        } catch (IllegalStateException e) {
            return ResponseEntity.status(409)
                    .body(Map.of("error", e.getMessage()));

        } catch (IllegalArgumentException e) {
            return ResponseEntity.badRequest()
                    .body(Map.of("error", e.getMessage()));
        }
    }

    @GetMapping("/rondas/{id}")
    public ResponseEntity<?> consultar(@PathVariable String id) {

        RondaVotacion ronda = servicio.consultar(id);

        if (ronda == null) {
            return ResponseEntity.notFound().build();
        }

        return ResponseEntity.ok(ronda);
    }

    @GetMapping("/rondas")
    public Map<String, RondaVotacion> consultarTodas() {
        return servicio.consultarTodas();
    }
}
