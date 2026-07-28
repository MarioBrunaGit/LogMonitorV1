import os
import logging

from datetime import datetime
from utils import logSetup, cargarConfig, cargarEstado, guardarEstado
from mail import mailAlert
from zabbix import zabbixAlert

# VARIABLES GLOBALES
CARPETA_SCRIPT = os.path.dirname(os.path.abspath(__file__))
ARCHIVO_CONFIG = os.path.join(CARPETA_SCRIPT, 'config.json')
ARCHIVO_ESTADO = os.path.join(CARPETA_SCRIPT, 'estado.json')
ARCHIVO_LOG_MONITOR = os.path.join(CARPETA_SCRIPT, 'monitor.log') 
ARCHIVO_LOCK = os.path.join(CARPETA_SCRIPT, 'monitor.lock')



def buscarErrores(ruta_log, ultimo_byte, errores_a_buscar):
    
    """Función que busca cuantos errores de "errores_a_buscar" hay en el log "ruta_log.log" a partir un 
    punto "ultimo_byte", al terminar, devuelve el numero de errores detectados, y el ultimo byte en el 
    que se ha quedado el programa."""
    contador_errores = {error: 0 for error in errores_a_buscar}   # inicializamos errores en 0

    with open(ruta_log, 'r', encoding='utf-8', errors='replace') as f:
        f.seek(ultimo_byte)

        for linea in f:
            for error in errores_a_buscar:
                if error in linea:
                    contador_errores[error] += 1
        nuevo_ultimo_byte = f.tell()     # f.tell nos dice en qué byte se encuentra el puntero al acabar.

    return contador_errores, nuevo_ultimo_byte



def resolverRutaLog(ruta_log):
    """Si 'ruta_log' viene como ruta relativa, la resuelve contra la carpeta del script.
    Evita fallos si el programa se lanza (p. ej. por el Programador de tareas de Windows)
    con un directorio de trabajo distinto al de la carpeta donde vive el script."""
    if ruta_log and not os.path.isabs(ruta_log):
        return os.path.join(CARPETA_SCRIPT, ruta_log)
    return ruta_log



def startMonitor():

    config = cargarConfig(ARCHIVO_CONFIG)
    estado = cargarEstado(ARCHIVO_ESTADO)


    # Comprobaciones previas
    if not config:
        logging.error("Ha ocurrido un error al cargar el archivo {0}.".format(ARCHIVO_CONFIG))
        return

    ruta_log = resolverRutaLog(config.get("ruta_log"))

    if not ruta_log:
        logging.error("La clave 'ruta_log' no está definida (o está vacía) en {0}.".format(ARCHIVO_CONFIG))
        return

    if not os.path.exists(ruta_log):
        logging.error("No se encontró el archivo de log de Oracle en: {0}".format(ruta_log))
        return

    ultimo_byte = estado.get(ruta_log, 0)

    if os.path.getsize(ruta_log) < ultimo_byte:     # Si el log actual pesa menos que ayer, significa que Oracle creó uno nuevo
        ultimo_byte = 0


    # Abrimos el log y empezamos a buscar
    contador_errores, nuevo_ultimo_byte = buscarErrores(ruta_log, ultimo_byte, config.get("errores_a_buscar", {}))

    # Guardamos el nuevo estado
    fecha_actual = datetime.now().strftime("%d-%m-%Y %H:%M:%S")
    fecha_ultima_revision = estado.get('ultima_revision', fecha_actual)

    nuevo_estado = {
        ruta_log: nuevo_ultimo_byte,
        "ultima_revision": fecha_actual
    }
    guardarEstado(ARCHIVO_ESTADO, nuevo_estado)


    # Salida de datos
    total_errores_encontrados = sum(contador_errores.values())
    logging.info("REPORTE DE MONITORIZACIÓN DEL SERVIDOR {0}, {1}".format(config.get("id_servidor", "NULL"), fecha_actual))

    # Salida por log:
    if total_errores_encontrados > 0:
        if total_errores_encontrados == 1:
            logging.info("Se ha detectado {0} error nuevo:".format(total_errores_encontrados))
        else:
            logging.info("Se han detectado {0} errores nuevos:".format(total_errores_encontrados))
        for error, cantidad in contador_errores.items():
            if cantidad > 0:
                logging.info("  -> {0}: {1} ocurrencias.".format(error, cantidad))
                
        configuracion_correo = config.get("configuracion_correo", {})
        configuracion_zabbix = config.get("configuracion_zabbix", {})
        
        # Salida por correo si (ACTIVO = TRUE) en configuracion_correo
        if configuracion_correo.get("activo") == True:
            logging.info("Avisando por correo a los administradores del servidor.")
            
            lista_errores = [
                (codigo, config.get("errores_a_buscar", {}).get(codigo, "Error detectado"), cantidad)
                for codigo, cantidad in contador_errores.items()
                if cantidad > 0
            ]
            mailAlert(lista_errores, fecha_ultima_revision, config)
        else:
            logging.info("Aviso: las alertas por correo están desactivadas en {}".format(ARCHIVO_CONFIG))
            
        # Salida por Zabbix si (ACTIVO = TRUE) en configuracion_zabbix
        if configuracion_zabbix.get("activo") == True:
            zabbixAlert(total_errores_encontrados, config)
        else:
            logging.info("Aviso: las alertas a Zabbix están desactivadas en {}".format(ARCHIVO_CONFIG))
            
    else:
        logging.info("No se detectaron errores nuevos.")
    logging.info("Monitorización realizada con éxito")

def main():
    """Punto de entrada. Usa un archivo de bloqueo (monitor.lock) para evitar que dos
    ejecuciones se solapen -- útil si la tarea programada dispara una nueva ejecución
    antes de que la anterior haya terminado (log muy grande, servidor lento, etc.)."""
    try:
        lock_fh = open(ARCHIVO_LOCK, 'x')
        lock_fh.close()
    except FileExistsError:
        logging.warning("Ya hay una ejecución en curso (existe {0}). Se omite esta ejecución.".format(ARCHIVO_LOCK))
        return
 
    try:
        startMonitor()
    except Exception:
        logging.exception("Error inesperado durante la monitorización.")
    finally:
        try:
            os.remove(ARCHIVO_LOCK)
        except OSError:
            pass
 
 
# Punto de entrada del programa
if __name__ == '__main__':          # Como tu int main() en c++, marco que procesar_log es la función principal
    logSetup(ARCHIVO_LOG_MONITOR)
    main()