#!/bin/bash
set -eu

NODO="${1:-}"

case "$NODO" in
    2|3|4|5) ;;
    *) echo "Identificador de nodo invalido"; exit 1 ;;
esac

IP="192.168.56.$((NODO+9))"

# Configurar identidad del nodo
sed -i -E "s/^127\.0\.1\.1[[:space:]].*/127.0.1.1 pc${NODO}/" /etc/hosts
hostnamectl set-hostname "pc${NODO}"

# Configurar red privada
cat > /etc/network/interfaces.d/ape8 <<RED
auto enp0s8
iface enp0s8 inet static
    address ${IP}
    netmask 255.255.255.0
RED

ifup enp0s8

# Generar identificador independiente
systemd-id128 new > /etc/machine-id
ln -sf /etc/machine-id /var/lib/dbus/machine-id

# Generar claves SSH independientes
rm -f /etc/ssh/ssh_host_*_key /etc/ssh/ssh_host_*_key.pub
ssh-keygen -A

echo "===== NODO CONFIGURADO ====="
hostname
ip -br addr

# Reiniciar para aplicar la nueva identidad
shutdown -r +1
