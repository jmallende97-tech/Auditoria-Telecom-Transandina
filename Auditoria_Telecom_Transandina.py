# -*- coding: utf-8 -*-
"""Script de auditoría y respaldo de Telecom Transandina.

Proyecto académico IACC.
Incluye manejo de excepciones, registro de auditoría,
variables de entorno y pruebas simuladas.
"""

import logging
import os
from datetime import datetime
from netmiko import ConnectHandler
from netmiko.exceptions import NetmikoTimeoutException
from unittest.mock import patch, MagicMock

# Credenciales mediante variables de entorno
USUARIO = os.getenv("NET_USER")
CONTRASENA = os.getenv("NET_PASSWORD")

# Configuración del registro de auditoría
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler("auditoria.log"),
        logging.StreamHandler()
    ],
    force=True
)

# Crear carpeta de respaldos
os.makedirs("respaldos", exist_ok=True)

def respaldar_configuracion(dispositivo):
    """Extrae y almacena la configuración mediante SSH."""

    nombre = dispositivo["host"]

    try:
        logging.info(f"Conectando con {nombre}")

        with ConnectHandler(**dispositivo) as conexion:
            configuracion = conexion.send_command(
                "show running-config"
            )

        fecha = datetime.now().strftime("%Y%m%d_%H%M%S")
        archivo = f"respaldos/{nombre}_{fecha}.txt"

        with open(archivo, "w", encoding="utf-8") as respaldo:
            respaldo.write(configuracion)

        logging.info(f"Respaldo exitoso: {archivo}")

    except NetmikoTimeoutException:
        logging.exception(
            f"Error de conexión: {nombre}. Timeout"
        )

    except Exception:
        logging.exception(f"Error inesperado en {nombre}")


# Dispositivos de prueba
nodo1 = {
    "device_type": "cisco_ios",
    "host": "Nodo_Santiago",
    "username": USUARIO,
    "password": CONTRASENA
}

nodo2 = {
    "device_type": "cisco_ios",
    "host": "Nodo_Regional",
    "username": USUARIO,
    "password": CONTRASENA
}

# Simulación de conexión exitosa
conexion_simulada = MagicMock()
conexion_simulada.__enter__.return_value = conexion_simulada

conexion_simulada.send_command.return_value = (
    "hostname Nodo_Santiago\n"
    "interface GigabitEthernet0/1\n"
    "ip address 192.168.1.1 255.255.255.0\n"
    "no shutdown\n"
    "end"
)

logging.info("PRUEBA 1: CONEXIÓN EXITOSA SIMULADA")

with patch("__main__.ConnectHandler",
           return_value=conexion_simulada):
    respaldar_configuracion(nodo1)

# Simulación de error de conexión
logging.info("PRUEBA 2: ERROR DE CONEXIÓN SIMULADO")

with patch("__main__.ConnectHandler",
           side_effect=NetmikoTimeoutException("Timeout")):
    respaldar_configuracion(nodo2)

logging.info("Proceso de auditoría finalizado")
