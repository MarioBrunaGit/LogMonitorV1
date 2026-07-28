import os
import smtplib
from datetime import datetime           # Librería para obtener fecha y hora
from email.mime.text import   MIMEText  # Librería para enviar el correo compatible con Python 3.4
import logging

def mailAlert(lista_errores, fecha_ultima_revision, config):

    """Construye y envía el email de alerta a los administradores.
    lista_errores: lista de tuplas (codigo, descripcion, cantidad), ya filtrada
                   para incluir solo los errores con cantidad > 0.
    """
    id_servidor = config.get("id_servidor", "NULL")
    configuracion_correo = config.get("configuracion_correo")

    lista_correos = configuracion_correo.get("correos_administradores", [])
    SMTP_SERVER = configuracion_correo.get("SMTP_SERVER", "smtp.gmail.com")
    SMTP_PORT = configuracion_correo.get("SMTP_PORT", 587)
    REMITENTE = configuracion_correo.get("REMITENTE", "")
    PASSWORD = configuracion_correo.get("PASSWORD", "") or os.environ.get("MONITOR_SMTP_PASSWORD", "")

    if not REMITENTE or not PASSWORD:
        logging.error("Faltan por establecer REMITENTE / PASSWORD en 'configuracion_correo'.")
        return

    if not lista_correos:
        logging.warning("No hay correos de envío configurados en 'configuracion_correo'.")
        return

    fecha_actual = datetime.now().strftime("%d-%m-%Y %H:%M:%S")

    cuerpo = "El monitor automático ha detectado nuevos errores en el log desde la última revisión:\n\n"
    cuerpo += "Fecha de la revisión: {0}\n".format(fecha_actual)
    cuerpo += "Fecha de la última revisión: {0}\n\n".format(fecha_ultima_revision)

    for codigo, descripcion, cantidad in lista_errores:
        cuerpo += "\t -> {0} ({1}): Ocurrió {2} veces.\n".format(codigo, descripcion, cantidad)

    cuerpo += "\nSe recomienda efectuar una revisión lo antes posible."
    
    msg = MIMEText(cuerpo, _charset='utf-8')
    msg['Subject'] = "Errores detectados en el servidor {}.".format(id_servidor)
    msg['From'] = REMITENTE    
    msg['To'] = ", ".join(lista_correos)
    
    
    try:
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT, timeout=15)
        server.starttls()
        server.login(REMITENTE, PASSWORD)
        server.send_message(msg)
        server.quit()
        logging.info("Correos de alerta enviados con éxito.")
    except Exception as e:
        logging.error("Error al intentar enviar el correo: {0}".format(e))