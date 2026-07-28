# Log monitoring script (EN):

Python script designed to periodically read a log file, detect a configurable set of error codes, keep track of where it left off between runs, and send automated alerts by email and/or Zabbix when new errors are found.

<https://github.com/MarioBrunaGit>

Tested on Windows 10, Windows 11 and Linux. The code is written in Python-3.4-compatible syntax (no f-strings, `.format()` is used instead), so it should also run on older systems that only have Python 3.4+.

### Requirements
* Python 3.4.4+ installed on the system.
* Read/write permissions in the script's folder (needed to create `estado.json`, `monitor.log` and `monitor.lock`).
* Internet connection, if email and/or Zabbix alerts are enabled.

Two independent switches in `config.json` — `configuracion_correo.activo` and `configuracion_zabbix.activo` — control whether email and Zabbix alerts are sent. Regardless of these switches, every run is always recorded in `monitor.log`.

## Contents
* `config.json` -> Program configuration file.
* `estado.json` -> DO NOT MODIFY. Auto-generated file that stores the last byte read from the log and the date of the last check.
* `monitor.log` -> Program's own execution log. Rotates automatically (`monitor.log` + up to 3 backups of 5 MB each) via `RotatingFileHandler`.
* `monitor.lock` -> Auto-created/removed on each run to stop two executions from overlapping. Safe to delete by hand if a crash leaves it behind (see Troubleshooting).
* `main.py` -> Main program: reads the log, counts errors, updates the state file and triggers the alerts.
* `utils.py` -> Handles logging setup and reading/writing the `.json` files.
* `mail.py` -> Builds and sends the email alert.
* `zabbix.py` -> Sends the error count to Zabbix using the native trapper protocol (the same one `zabbix_sender` uses), with no external library dependency.
* `README.md` -> This file.

## Configuration
Before running the script, you must configure the `config.json` file:

    {
    "ruta_log":                 "PATH OF THE LOG FILE TO MONITOR (a relative path is resolved against the script's own folder)",
    "id_servidor":              "ID OF THE SERVER RUNNING THE PROGRAM",
    "errores_a_buscar": {
                                "ERROR CODE": "ERROR DESCRIPTION",
                                ...
        },
    "configuracion_correo":{
        "activo":               TRUE | FALSE,
        "correos_administradores":[
                                "ADMIN-EMAIL-1",
                                ...
        ],
        "SMTP_SERVER":          "smtp.YOURDOMAIN.com",
        "SMTP_PORT":            SMTP PORT (e.g. 587),
        "REMITENTE":            "EMAIL ADDRESS USED TO SEND ALERTS",
        "PASSWORD":             "EMAIL PASSWORD (can be left empty, see note below)"
        },
    "configuracion_zabbix": {
        "activo":               TRUE | FALSE,
        "servidor_ip":          "ZABBIX SERVER IP",
        "puerto":               ZABBIX PORT (default 10051 if omitted),
        "nombre_host_en_zabbix": "HOST NAME AS REGISTERED IN ZABBIX",
        "zabbix_key":           "TRAPPER ITEM KEY (default 'oracle.log.errores' if omitted)"
        }
    }

> **Password / security note:** the SMTP password does not have to be stored in plain text inside `config.json`. If `PASSWORD` is left empty, the script falls back to the `MONITOR_SMTP_PASSWORD` environment variable — this is the recommended way to run it in production.

> **Zabbix note:** the target host must already have a *Zabbix trapper* item configured with the same key set in `zabbix_key`, otherwise Zabbix will reject the value.

An example of a valid `config.json`:

    {
    "ruta_log": "alert_setm.log",
    "id_servidor": "954654",
    "errores_a_buscar": {
        "ORA-00600": "Internal error",
        "ORA-07445": "Exception encountered: core dump",
        "ORA-01578": "Data block corrupted",
        "ORA-01157": "Cannot identify/lock data file",
        "ORA-01110": "Cannot identify/lock data file",
        "ORA-01033": "Oracle initialization or shutdown in progress",
        "ORA-01114": "File errors",
        "ORA-01122": "File errors",
        "ORA-01652": "Unable to extend temp segment",
        "ORA-01654": "Unable to extend data/index file",
        "ORA-00001": "unique constraint violated"
        },
    "configuracion_correo":{
        "activo": true,
        "correos_administradores":[
            "admin1@yourcompany.com",
            "admin2@yourcompany.com"
        ],
        "SMTP_SERVER": "smtp.gmail.com",
        "SMTP_PORT": 587,
        "REMITENTE": "alerts@gmail.com",
        "PASSWORD": ""
        },
    "configuracion_zabbix": {
        "activo": false,
        "servidor_ip": "",
        "puerto": 10051,
        "nombre_host_en_zabbix": "",
        "zabbix_key": "oracle.log.errores"
        }
    }

## Running it
Schedule `main.py` to run periodically (e.g. Windows Task Scheduler, or a `cron` job on Linux). Each run only processes the lines appended since the previous run, so it's safe to schedule it frequently (every few minutes). If the monitored log file is ever replaced with a new, smaller one, the script detects this automatically and restarts reading from byte 0.

## Troubleshooting
* If the program crashes abruptly (e.g. the server is forced off mid-run), `monitor.lock` can get "stuck" without being deleted, and every future run will then skip itself thinking one is still in progress. If you ever see "Ya hay una ejecución en curso" in the log but know that isn't true, just delete `monitor.lock` by hand.
* If `configuracion_correo.activo` is `true` but no emails go out, check that `REMITENTE` and `PASSWORD` (or `MONITOR_SMTP_PASSWORD`) are both set — otherwise the script logs an error and skips sending.
* If `configuracion_zabbix.activo` is `true` but the value never reaches Zabbix, check that `servidor_ip` and `nombre_host_en_zabbix` are set, and that the target host has a trapper item matching `zabbix_key`.


# Programa de monitorización de logs (ES):

Script desarrollado en Python diseñado para leer periódicamente un archivo de logs, detectar un conjunto configurable de códigos de error, recordar por dónde se quedó entre ejecuciones, y enviar alertas automáticas por correo electrónico y/o Zabbix cuando se detectan errores nuevos.

<https://github.com/MarioBrunaGit>

Probado en Windows 10, Windows 11 y Linux. El código está escrito con sintaxis compatible con Python 3.4 (no usa f-strings, sino `.format()`), por lo que también debería funcionar en sistemas más antiguos con Python 3.4+.

### Requisitos
* Python 3.4.4+ instalado en el sistema.
* Permisos de lectura/escritura en la carpeta del script (necesarios para crear `estado.json`, `monitor.log` y `monitor.lock`).
* Conexión a internet, si se activan las alertas por correo y/o Zabbix.

Dos interruptores independientes en `config.json` —`configuracion_correo.activo` y `configuracion_zabbix.activo`— controlan si se envían alertas por correo y a Zabbix respectivamente. Independientemente de estos interruptores, cada ejecución queda siempre registrada en `monitor.log`.

## Contenido
* `config.json` -> Archivo de configuración del programa.
* `estado.json` -> NO MODIFICAR. Archivo autogenerado que guarda el último byte leído del log y la fecha de la última revisión.
* `monitor.log` -> Log de la propia ejecución del programa. Rota automáticamente (`monitor.log` + hasta 3 copias de 5 MB cada una) mediante `RotatingFileHandler`.
* `monitor.lock` -> Se crea y se borra automáticamente en cada ejecución para evitar que dos ejecuciones se solapen. Se puede borrar a mano sin problema si un cierre brusco lo deja "atascado" (ver Soluciones a errores).
* `main.py` -> Programa principal: lee el log, cuenta los errores, actualiza el archivo de estado y dispara las alertas.
* `utils.py` -> Encargado de la configuración del logging y de la lectura/escritura de los archivos `.json`.
* `mail.py` -> Encargado de construir y enviar la alerta por correo electrónico.
* `zabbix.py` -> Envía el número de errores a Zabbix usando el protocolo nativo de trapper (el mismo que usa `zabbix_sender`), sin depender de ninguna librería externa.
* `README.md` -> Este archivo.

## Configuración
Antes de ejecutar el script, debes configurar el archivo `config.json`:

    {
    "ruta_log":                 "RUTA DEL ARCHIVO DE LOG A MONITORIZAR (si es relativa, se resuelve contra la carpeta del propio script)",
    "id_servidor":              "ID DEL SERVIDOR QUE EJECUTA EL PROGRAMA",
    "errores_a_buscar": {
                                "CÓDIGO DE ERROR": "DESCRIPCIÓN DE ERROR",
                                ...
        },
    "configuracion_correo":{
        "activo":               TRUE | FALSE,
        "correos_administradores":[
                                "CORREO-ADMIN1",
                                ...
        ],
        "SMTP_SERVER":          "smtp.TUDOMINIO.com",
        "SMTP_PORT":            PUERTO SMTP (p. ej. 587),
        "REMITENTE":            "CORREO USADO PARA ENVIAR LAS ALERTAS",
        "PASSWORD":             "CONTRASEÑA DEL CORREO (se puede dejar vacía, ver nota abajo)"
        },
    "configuracion_zabbix": {
        "activo":               TRUE | FALSE,
        "servidor_ip":          "IP DEL SERVIDOR ZABBIX",
        "puerto":               PUERTO DE ZABBIX (por defecto 10051 si se omite),
        "nombre_host_en_zabbix": "NOMBRE DE HOST REGISTRADO EN ZABBIX",
        "zabbix_key":           "CLAVE DEL ITEM TRAPPER (por defecto 'oracle.log.errores' si se omite)"
        }
    }

> **Nota sobre la contraseña / seguridad:** no hace falta guardar la contraseña del correo en texto plano dentro de `config.json`. Si `PASSWORD` se deja vacía, el script recurre a la variable de entorno `MONITOR_SMTP_PASSWORD` — es la forma recomendada de ejecutarlo en producción.

> **Nota sobre Zabbix:** el host de destino debe tener ya configurado un ítem de tipo *Zabbix trapper* con la misma clave indicada en `zabbix_key`, o Zabbix rechazará el valor.

Un ejemplo de un `config.json` correcto sería:

    {
    "ruta_log": "alert_setm.log",
    "id_servidor": "954654",
    "errores_a_buscar": {
        "ORA-00600": "Internal error",
        "ORA-07445": "Exception encountered: core dump",
        "ORA-01578": "Data block corrupted",
        "ORA-01157": "Cannot identify/lock data file",
        "ORA-01110": "Cannot identify/lock data file",
        "ORA-01033": "Oracle initialization or shutdown in progress",
        "ORA-01114": "File errors",
        "ORA-01122": "File errors",
        "ORA-01652": "Unable to extend temp segment",
        "ORA-01654": "Unable to extend data/index file",
        "ORA-00001": "unique constraint violated"
        },
    "configuracion_correo":{
        "activo": true,
        "correos_administradores":[
            "admin1@tuempresa.com",
            "admin2@tuempresa.com"
        ],
        "SMTP_SERVER": "smtp.gmail.com",
        "SMTP_PORT": 587,
        "REMITENTE": "correo-alertas@gmail.com",
        "PASSWORD": ""
        },
    "configuracion_zabbix": {
        "activo": false,
        "servidor_ip": "",
        "puerto": 10051,
        "nombre_host_en_zabbix": "",
        "zabbix_key": "oracle.log.errores"
        }
    }

## Ejecución
Programa `main.py` para que se ejecute periódicamente (por ejemplo, con el Programador de tareas de Windows o una tarea `cron` en Linux). Cada ejecución solo procesa las líneas añadidas desde la ejecución anterior, así que es seguro programarlo con frecuencia (cada pocos minutos). Si el archivo de log monitorizado se sustituye por uno nuevo más pequeño, el script lo detecta automáticamente y vuelve a leer desde el byte 0.

## Soluciones a errores
* Si el programa se cae de forma muy brusca (por ejemplo, apagan el servidor a la fuerza a media ejecución), `monitor.lock` podría quedarse "atascado" sin borrarse, y entonces todas las ejecuciones futuras se saltarían pensando que sigue habiendo una en marcha. Si alguna vez ves en el log el mensaje "Ya hay una ejecución en curso" pero sabes que no es cierto, la solución es simplemente borrar `monitor.lock` a mano.
* Si `configuracion_correo.activo` está en `true` pero no llega ningún correo, comprueba que `REMITENTE` y `PASSWORD` (o `MONITOR_SMTP_PASSWORD`) estén establecidos — si no, el script registra un error en el log y no llega a enviar nada.
* Si `configuracion_zabbix.activo` está en `true` pero el valor nunca llega a Zabbix, comprueba que `servidor_ip` y `nombre_host_en_zabbix` estén rellenos, y que el host de destino tenga un ítem trapper con la `zabbix_key` correspondiente.
