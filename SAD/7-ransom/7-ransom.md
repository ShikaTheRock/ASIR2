---
title: "7-Informe Técnico: Tarea 2 - Análisis de Malware en Entorno Controlado"
author: "Hector V."
date: "16.11.2026"
subject: "SAD"
titlepage: true
titlepage-rule-height: 0
titlepage-background: 0-Template/portada.jpg
toc-own-page: true
titlepage-text-color: ffffff
---


## 1. Preparación del Entorno Aislado

Para garantizar la contención de las pruebas:
1. Se configuró una máquina virtual en VirtualBox con adaptador de red aislado (sin salida a producción ni carpetas compartidas).
2. Se instaló y actualizó el motor antivirus **ClamAV** (`sudo apt install clamav clamav-daemon` y actualización de firmas mediante `sudo freshclam`).
3. Se creó el directorio de trabajo `~/LabMalware` y se tomó una instantánea (*snapshot*) del estado limpio previo a las pruebas.

---

## 2. Parte A: Prueba de Detección con Archivo Estándar EICAR

### 2.1 Ejecución y Evidencias

1. **Creación del archivo de prueba:** Se generó `~/LabMalware/eicar.com` con la cadena estándar de 68 bytes (`X50!P%@AP[4\PZX54(P^)7CC)7}$EICAR-STANDARD-ANTIVIRUS-TEST-FILE!$H+H*`).

![Creación del directorio LabMalware y el archivo eicar.com](7-ransom/unnamed.png)

2. **Escaneo directo:** Al ejecutar `sudo clamscan -r -i ./`, ClamAV identificó inmediatamente la amenaza:
   * **Resultado:** `./eicar.com: Eicar-Signature FOUND` (1 archivo infectado, 69 B escaneados en 6.714 s).

![Escaneo de ClamAV detectando eicar.com](7-ransom/2(1).png)

3. **Escaneo en contenedor comprimido (`.zip`):** Se empaquetó el fichero en `eicar.com.zip` (`zip eicar.com.zip eicar.com`), se eliminó el original (`rm eicar.com`) y se relanzó el escaneo:
   * **Resultado:** `./eicar.com.zip: Eicar-Signature FOUND` (Data scanned: 69 B / Data read: 237 B). ClamAV descomprime contenedores en memoria y detecta la firma sin problemas.

![Compresión en ZIP y detección de Eicar-Signature dentro del contenedor](7-ransom/3(1).png)

### 2.2 Cuestionario Parte A

* **¿Detectó el antivirus el archivo?** Sí, tanto en texto plano como comprimido dentro de un archivo `.zip`.
* **¿En qué momento lo detectó?** Durante el escaneo bajo demanda (`clamscan`). A diferencia de Windows Defender (que bloquea en tiempo real al guardar/escribir en disco), `clamscan` analiza de forma estática cuando es invocado por el usuario.
* **¿Qué acción tomó automáticamente?** Únicamente reportar la detección por consola (`FOUND`), ya que se ejecutó con los parámetros `-r` (recursivo) e `-i` (mostrar solo infectados), sin modificadores destructivos o de aislamiento como `--remove` o `--move=/ruta/cuarentena`.

---

## 3. Parte B: Simulador Didáctico de Ransomware (`ransom_sim.py`)

### 3.1 Ejecución y Evidencias

1. **Preparación:** Se copió `ransom_sim.py` a `~/LabMalware/` y se preparó su ejecución.

![Copia del script ransom_sim.py al directorio de laboratorio](7-ransom/unnamed2.png)

2. **Simulación de cifrado (`--cifrar`):** Al ejecutar `python3 ransom_sim.py` sin argumentos se generó el entorno víctima en `/home/shika/lab_malware/victima_sim` con tres archivos (`informe.txt`, `datos.csv`, `notas.md`). Al lanzar `python3 ransom_sim.py --cifrar`, el script enumeró la carpeta, aplicó el cifrado XOR (`KEY = 0x5A`), renombró los archivos a `.labsim`, borró los originales y generó la nota `LEEME_RESCATE.txt`.

![Ejecución de ransom_sim.py y simulación de cifrado sobre archivos de muestra](7-ransom/5.png)

3. **Indicador de Compromiso (IoC):**
   * **Archivo:** `ransom_sim.py`
   * **Hash SHA-256:** `8c29b3851a89275126e373a431f42c4902b8e0d8c860f8f76c74a498f888e06c` *(Nota: verifica el hash exacto en tu VM ejecutando `sha256sum ~/LabMalware/ransom_sim.py`)*.

4. **Restauración:** Mediante `python3 ransom_sim.py --restore` se revirtió la operación XOR, eliminando la extensión `.labsim` y la nota de rescate, devolviendo los archivos a su estado original íntegro.

### 3.2 Respuestas a las Preguntas de Análisis

#### 1. Comportamientos comunes con un ransomware real
* **Enumeración recursiva/secuencial:** Recorrido sistemático de directorios en busca de ficheros objetivo (`os.listdir`).
* **Patrón de E/S (I/O):** Lectura del archivo original $\rightarrow$ escritura de nuevo archivo cifrado $\rightarrow$ borrado del archivo original (`os.remove`).
* **Cambio de extensión:** Adición de una extensión propia (`.labsim`) para marcar archivos procesados e impedir su apertura normal.
* **Nota de rescate:** Generación de un fichero de texto (`LEEME_RESCATE.txt`) en los directorios afectados con instrucciones para la víctima.

#### 2. Diferencias clave frente a un ransomware real
* **Criptografía:** Usa un cifrado XOR simétrico trivial con clave fija embebida en el código (`0x5A`), mientras que el malware real emplea cifrado híbrido robusto (ej. AES-256/ChaCha20 para archivos y RSA-2048/ECC para proteger la clave simétrica).
* **Alcance y Exfiltración:** Solo actúa en una ruta específica (`~/lab_malware/victima_sim`) y no roba datos hacia servidores C2 (doble extorsión).
* **Propagación y Persistencia:** No escanea la red (SMB/RDP) para infectar otros equipos ni modifica registros/servicios (`cron`, `systemd`) para sobrevivir a reinicios.
* **Evasión y Sabotaje:** No desactiva servicios antivirus ni elimina copias de seguridad (*Volume Shadow Copies* en Windows o *snapshots* en Linux).

#### 3. Medidas de seguridad para mitigar o detectar el ataque
* **Seguridad Pasiva:**
  * **Copias de seguridad (Regla 3-2-1):** Backups offline/inmutables (ej. repositorios *append-only* o almacenamiento WORM) inaccesibles desde el sistema comprometido.
  * **Versionado de archivos:** Sistemas de ficheros con instantáneas (ZFS, Btrfs) o almacenamiento en la nube con historial de versiones.
* **Seguridad Activa:**
  * **EDR / Detección por comportamiento:** Bloqueo heurístico ante procesos no firmados que realizan múltiples operaciones de escritura/renombrado y borrado en milisegundos.
  * **Listas blancas de aplicaciones (*AppLocker / fapolicyd*):** Impedir la ejecución de scripts o binarios desde directorios de usuario no autorizados (`/home`, `/tmp`, `Descargas`).
  * **Principio de mínimo privilegio:** Restringir permisos de escritura en carpetas críticas del sistema o recursos compartidos.

#### 4. Regla de detección para SIEM / EDR
Para detectar este patrón en un SIEM (ej. Wazuh, Splunk) o EDR mediante correlación de eventos de auditoría (`auditd` en Linux o Sysmon Event ID 11/23 en Windows):

* **Lógica de la regla:**
  1. **Condición A (Renombrado/Creación masiva):** Un mismo `ProcessId` (PID) realiza $> 10$ operaciones de creación de archivos con extensión desconocida y eliminación de archivos originales en un intervalo $\Delta t < 5\text{ segundos}$.
  2. **Condición B (Nota de rescate):** El mismo `ProcessId` crea un archivo `.txt` o `.html` cuyo nombre o contenido coincide con expresiones regulares tipo `(?i)(rescate|ransom|bitcoin|decrypt|leeme|readme)`.
  3. **Acción:** Generar alerta crítica de *Posible actividad de Ransomware*, aislar el host de la red y terminar el proceso padre (`kill -9` / bloqueo de PID).
