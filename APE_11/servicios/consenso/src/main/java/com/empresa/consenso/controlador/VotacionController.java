package com.empresa.consenso.controlador;

import com.empresa.consenso.modelo.RondaVotacion;
import com.empresa.consenso.modelo.Voto;
import com.empresa.consenso.servicio.BullyService;
import com.empresa.consenso.servicio.VotacionService;

import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.Map;

@RestController
@RequestMapping("/api/votacion")
public class VotacionController {

    private final VotacionService votacion;
    private final BullyService bully;

    public VotacionController(
            VotacionService votacion,
            BullyService bully) {

        this.votacion = votacion;
        this.bully = bully;
    }

    public record SolicitudVotacion(String transaccionId) {}

    public record ConfiguracionVoto(Voto voto) {}

    @PostMapping("/iniciar")
    public ResponseEntity<?> iniciar(
            @RequestBody SolicitudVotacion solicitud) {

        try {

            RondaVotacion ronda = votacion.iniciarVotacion(
                    solicitud.transaccionId());

            return ResponseEntity
                    .status(HttpStatus.ACCEPTED)
                    .body(ronda);

        } catch (IllegalStateException e) {

            return ResponseEntity
                    .status(HttpStatus.CONFLICT)
                    .body(Map.of(
                            "error", e.getMessage(),
                            "nodo", bully.getNodoId(),
                            "coordinador", bully.getCoordinador()
                    ));

        } catch (IllegalArgumentException e) {

            return ResponseEntity.badRequest()
                    .body(Map.of("error", e.getMessage()));
        }
    }

    @GetMapping("/rondas")
    public Map<String, RondaVotacion> consultarRondas() {
        return votacion.consultarRondas();
    }

    @GetMapping("/rondas/{id}")
    public ResponseEntity<?> consultarRonda(
            @PathVariable String id) {

        RondaVotacion ronda = votacion.consultarRonda(id);

        if (ronda == null) {
            return ResponseEntity
                    .status(HttpStatus.NOT_FOUND)
                    .body(Map.of(
                            "error", "Ronda no encontrada",
                            "rondaId", id
                    ));
        }

        return ResponseEntity.ok(ronda);
    }

    @GetMapping("/voto")
    public Map<String, Object> consultarVoto() {

        return Map.of(
                "nodo", bully.getNodoId(),
                "coordinador", bully.getCoordinador(),
                "voto", votacion.getVotoLocal()
        );
    }

    @PutMapping("/voto")
    public ResponseEntity<?> configurarVoto(
            @RequestBody ConfiguracionVoto configuracion) {

        try {

            votacion.setVotoLocal(configuracion.voto());

            return ResponseEntity.ok(Map.of(
                    "nodo", bully.getNodoId(),
                    "voto", votacion.getVotoLocal(),
                    "mensaje", "Voto actualizado correctamente"
            ));

        } catch (IllegalArgumentException e) {

            return ResponseEntity.badRequest()
                    .body(Map.of("error", e.getMessage()));
        }
    }
}
