import socket
import struct
import json
import time
import logging


def _recibirExacto(sock, n):
    """Lee exactamente n bytes del socket. recv() puede devolver menos de golpe,
    así que hay que insistir hasta completar los n bytes."""
    datos = b''
    while len(datos) < n:
        trozo = sock.recv(n - len(datos))
        if not trozo:
            raise ConnectionError("El servidor Zabbix cerró la conexión antes de tiempo.")
        datos += trozo
    return datos


def zabbixAlert(valor, config):
    """Envía 'valor' a un item trapper de Zabbix usando el protocolo nativo (el mismo
    que usa zabbix_sender), sin depender de ninguna librería externa.

    Requiere que en Zabbix exista un item de tipo 'Trampa Zabbix' (Zabbix trapper) en el
    host indicado, con la clave (key) configurada en 'zabbix_key'.
    """
    configuracion_zabbix = config.get("configuracion_zabbix", {})

    servidor_ip = configuracion_zabbix.get("servidor_ip", "")
    puerto = configuracion_zabbix.get("puerto") or 10051
    nombre_host = configuracion_zabbix.get("nombre_host_en_zabbix", "")
    clave_item = configuracion_zabbix.get("zabbix_key") or "oracle.log.errores"

    if not servidor_ip or not nombre_host:
        logging.error("Faltan 'servidor_ip' / 'nombre_host_en_zabbix' en 'configuracion_zabbix'.")
        return

    payload = {
        "request": "sender data",
        "data": [
            {
                "host": nombre_host,
                "key": clave_item,
                "value": str(valor)
            }
        ],
        "clock": int(time.time())
    }

    datos_json = json.dumps(payload).encode('utf-8')
    cabecera = b'ZBXD\x01' + struct.pack('<Q', len(datos_json))
    paquete = cabecera + datos_json

    try:
        sock = socket.create_connection((servidor_ip, puerto), timeout=10)
        try:
            sock.sendall(paquete)

            respuesta_cabecera = _recibirExacto(sock, 5)
            if respuesta_cabecera != b'ZBXD\x01':
                logging.warning("Respuesta inesperada del servidor Zabbix (cabecera no reconocida).")
                return

            longitud = struct.unpack('<Q', _recibirExacto(sock, 8))[0]
            respuesta = _recibirExacto(sock, longitud) if longitud > 0 else b''
            logging.info("Notificación enviada a Zabbix: {0}".format(respuesta.decode('utf-8', errors='replace')))
        finally:
            sock.close()
    except Exception as e:
        logging.error("Error al intentar enviar la notificación a Zabbix: {0}".format(e))