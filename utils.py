import os
from datetime import datetime
import json                             # Libreria JSON para leer y entender archivos
import logging
from logging.handlers import RotatingFileHandler


def logSetup(ARCHIVO_LOG_MONITOR):

    """Configura el logging del propio monitor (distinto del log de Oracle que vigila).
    Escribe en un archivo que rota automáticamente para no crecer sin límite,
    y además imprime por consola, para cuando lo ejecutas a mano y quieres ver algo.
    Llamar una sola vez, al arrancar el programa (en el bloque __main__).

    """

    logger = logging.getLogger()
    logger.setLevel(logging.INFO)

    formato = logging.Formatter('%(asctime)s [%(levelname)s] %(message)s', datefmt='%d-%m-%Y %H:%M:%S')

    # maxBytes=5MB, backupCount=3 -> como mucho monitor.log + 3 copias antiguas (monitor.log.1, .2, .3)

    manejador_archivo = RotatingFileHandler(ARCHIVO_LOG_MONITOR, maxBytes=5 * 1024 * 1024,
                                             backupCount=3, encoding='utf-8')

    manejador_archivo.setFormatter(formato)
    logger.addHandler(manejador_archivo)

    manejador_consola = logging.StreamHandler()
    manejador_consola.setFormatter(formato)
    logger.addHandler(manejador_consola)

    logging.info("Iniciando monitorización de Oracle...")


def cargarConfig(ARCHIVO_CONFIG):

    """Función que lee el archivo de configuración y lo convierte en un diccionario de Python."""
    try:
        with open(ARCHIVO_CONFIG, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        logging.error("ERROR: No se encuentra el archivo {0}.".format(ARCHIVO_CONFIG))
        return None
    except ValueError:
        logging.error("ERROR: El formato del archivo {0} no es válido.".format(ARCHIVO_CONFIG))
        return None

def cargarEstado(ARCHIVO_ESTADO):

    """Función que abre el archivo ARCHIVO_ESTADO para saber el byte en el que se terminó de leer el log en la última lectura."""
    if os.path.exists(ARCHIVO_ESTADO):
        try:
            with open(ARCHIVO_ESTADO, 'r', encoding='utf-8') as f:
                return json.load(f)
        except ValueError: #Uso esto en vez de json.JSONDecodeError para que funcione en py 3.4.4
            logging.warning("El archivo {0} estaba corrupto. Se reiniciará el estado.".format(ARCHIVO_ESTADO))
            return {}       # Si el archivo está roto, devolvemos el byte 0 para no romper el script
    return {}               # Si no existe (primera ejecución, reset), devolvemos el byte 0


def guardarEstado(ARCHIVO_ESTADO, estado):

    """Función que guarda el byte actual de lectura para la próxima lectura."""
    with open(ARCHIVO_ESTADO, 'w', encoding='utf-8') as f:      # Con la "w", reescribe el archivo ARCHIVO_ESTADO
        json.dump(estado, f, indent=4)