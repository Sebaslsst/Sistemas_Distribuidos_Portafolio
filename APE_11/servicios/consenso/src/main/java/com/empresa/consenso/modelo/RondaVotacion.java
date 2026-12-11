package com.empresa.consenso.modelo;

import java.util.Map;
import java.util.TreeMap;

public class RondaVotacion {

    private final String rondaId;
    private final String transaccionId;
    private final int coordinador;
    private final long inicio;

    private final Map<Integer, Voto> votos = new TreeMap<>();

    private EstadoVotacion estado = EstadoVotacion.PENDIENTE;

    public RondaVotacion(
            String rondaId,
            String transaccionId,
            int coordinador) {

        this.rondaId = rondaId;
        this.transaccionId = transaccionId;
        this.coordinador = coordinador;
        this.inicio = System.currentTimeMillis();
    }

    public synchronized boolean registrarVoto(int nodo, Voto voto) {

        if (estado != EstadoVotacion.PENDIENTE || voto == null) {
            return false;
        }

        return votos.putIfAbsent(nodo, voto) == null;
    }

    public synchronized long contarVotos(Voto voto) {
        return votos.values().stream()
                .filter(v -> v == voto)
                .count();
    }

    public synchronized int totalVotos() {
        return votos.size();
    }

    public String getRondaId() {
        return rondaId;
    }

    public String getTransaccionId() {
        return transaccionId;
    }

    public int getCoordinador() {
        return coordinador;
    }

    public long getInicio() {
        return inicio;
    }

    public synchronized Map<Integer, Voto> getVotos() {
        return new TreeMap<>(votos);
    }

    public synchronized EstadoVotacion getEstado() {
        return estado;
    }

    public synchronized void setEstado(EstadoVotacion estado) {
        if (this.estado == EstadoVotacion.PENDIENTE) {
            this.estado = estado;
        }
    }
}
