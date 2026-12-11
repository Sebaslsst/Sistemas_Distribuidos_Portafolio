package com.empresa.consenso.modelo;

public record MensajeVotacion(
    TipoMensajeVotacion tipo,
    String rondaId,
    String transaccionId,
    int origen,
    int destino,
    Voto voto,
    EstadoVotacion decision,
    long timestamp
) {
}
