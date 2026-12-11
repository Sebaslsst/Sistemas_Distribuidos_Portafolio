package com.empresa.consenso.modelo;

public record MensajeEleccion(
    TipoMensaje tipo,
    int origen,
    int destino,
    String eleccionId,
    long timestamp
) {
}
