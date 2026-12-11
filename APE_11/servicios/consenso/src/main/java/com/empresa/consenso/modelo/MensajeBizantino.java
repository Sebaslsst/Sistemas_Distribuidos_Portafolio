package com.empresa.consenso.modelo;

public record MensajeBizantino(
        String tipo,
        String rondaId,
        String transaccionId,
        int coordinador,
        int origen,
        int destino,
        Voto voto
) {}
