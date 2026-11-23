---
title: "2 - Instalación de Oracle e informes"
author: "Hector V."
date: "17.11.2026"
subject: "ASGBD"
titlepage: true
titlepage-rule-height: 0
titlepage-background: ../0-Template/portada.jpg
toc-own-page: true
toc: true
titlepage-text-color: ffffff
---


# Guía de la práctica, paso a paso


## 1. Qué pide la práctica

El PDF `PR1-1_Instalacion_Oracle_Informes.pdf` pide seis apartados:

1. Instalar Oracle y Oracle SQL Developer.
2. Crear los tablespaces `ts_dietaganadera` y `ts_hospital`, y alojar en ellos las tablas de las dos bases de datos del curso anterior. El enunciado propone nombres de tabla que empiecen por `t_` para poder filtrarlas.
3. Mostrar qué tablas puede ver `SYS`.
4. Crear `admin_dieta` y `admin_hospital`, asignarles sus tablespaces, crear una conexión para cada uno y mostrar sus tablas.
5. Investigar los informes automáticos de Oracle: dónde están, cómo se llaman y qué contienen.
6. Crear archivos con `SPOOL`, probar distintas opciones y explicar su funcionamiento.

La guía sigue ese orden para que se pueda comprobar cada punto.

## 2. Antes de empezar: qué hay realmente en el ZIP

El ZIP contiene 20 elementos:

- `compose.yml`
- `base_datos_oracle.sql`
- `dietaganadera_oracle.sql`
- `spool.ext`
- `PR1-1_Instalacion_Oracle_Informes.pdf`
- Las 15 capturas `1.png` a `15.png`

**Importante sobre MariaDB y Oracle:** el enunciado dice que las bases de datos se habían trabajado el curso anterior en MariaDB. Sin embargo, los dos scripts SQL que están dentro de este ZIP se llaman `base_datos_oracle.sql` y `dietaganadera_oracle.sql`, y su contenido ya utiliza sintaxis de Oracle. No hay dentro del ZIP un fichero SQL original de MariaDB. Por eso, puedo explicar y señalar las adaptaciones que se ven en los scripts Oracle, pero no puedo hacer una comparación literal sentencia por sentencia con un original MariaDB que no se ha adjuntado.

## 3. Apartado 1: instalación de Oracle en Docker

### 3.1. El archivo `compose.yml`

En la captura 1 se ve el contenido del fichero Compose. El mismo fichero está incluido en el ZIP. Su contenido es:

```yaml
services:
  oracle:
    image: gvenzl/oracle-free:23-slim
    container_name: oracle-db
    restart: unless-stopped
    ports:
      - "1521:1521"
    environment:
      ORACLE_PASSWORD: "Oracle123"
      APP_USER: "app"
      APP_USER_PASSWORD: "App123"
    volumes:
      - oracle_data2:/opt/oracle/oradata
    healthcheck:
      test: ["CMD", "healthcheck.sh"]
      interval: 10s
      timeout: 5s
      retries: 10
      start_period: 60s

volumes:
  oracle_data2:
```

Qué significa cada parte:

- `services`: define los servicios que Docker Compose va a levantar.
- `oracle`: nombre interno del servicio.
- `image: gvenzl/oracle-free:23-slim`: imagen de Oracle Database Free, versión 23 slim.
- `container_name: oracle-db`: fija el nombre del contenedor.
- `restart: unless-stopped`: Docker intenta volver a iniciarlo si se detiene, salvo que se haya parado expresamente.
- `ports: "1521:1521"`: publica el puerto 1521 del contenedor en el puerto 1521 del equipo. Es el puerto habitual de conexión de Oracle.
- `ORACLE_PASSWORD`: contraseña de administración inicial que configura la imagen.
- `APP_USER` y `APP_USER_PASSWORD`: hacen que la imagen cree un usuario de aplicación llamado `app`.
- `volumes`: conserva los datos de Oracle en un volumen Docker llamado `oracle_data2`, aunque se elimine y vuelva a crear el contenedor.
- `healthcheck`: ejecuta `healthcheck.sh` para que Docker pueda comprobar cuándo el servicio está preparado.

**Seguridad:** las contraseñas que aparecen en el Compose son valores de ejemplo que están escritos en el fichero entregado. Para un entorno real conviene cambiarlas y no publicar el fichero con contraseñas reales.

### 3.2. Crear el contenedor

Abre una terminal en la carpeta donde está guardado `compose.yml`. Comprueba primero que estás en esa carpeta:

```bash
ls
```

En Windows PowerShell puedes usar:

```powershell
Get-ChildItem
```

Levanta el servicio en segundo plano:

```bash
docker compose up -d
```

- `docker compose`: utiliza Docker Compose.
- `up`: crea e inicia los servicios declarados en el YAML.
- `-d`: deja el contenedor ejecutándose en segundo plano.

Comprueba que existe:

```bash
docker ps
```

Para ver también contenedores detenidos:

```bash
docker ps -a
```

Para revisar el arranque y posibles errores:

```bash
docker logs oracle-db
```

La captura 2 muestra una salida de `docker ps` donde aparece `oracle-db`, la imagen `gvenzl/oracle-free:23-slim`, el estado de ejecución y el puerto publicado `0.0.0.0:1521->1521/tcp`.

> La captura acredita que el contenedor llegó a estar en ejecución. No acredita por sí sola todos los comandos anteriores; son los comandos de comprobación que permiten repetir el proceso.

### 3.3. Datos de conexión desde SQL Developer

La captura 3 muestra la ventana de creación de una conexión de SQL Developer. Se distinguen estos datos:

- Tipo: Oracle.
- Usuario: `app`.
- Host: `localhost`.
- Puerto: `1521`.
- Tipo de conexión: básica.
- Nombre del servicio: `FREEPDB1`.

Para repetir la conexión:

1. Abre Oracle SQL Developer.
2. Pulsa el botón de nueva conexión.
3. Pon un nombre descriptivo, por ejemplo `APP_LOCAL`.
4. Escribe el usuario `app` y la contraseña configurada en `APP_USER_PASSWORD` del Compose.
5. Host: `localhost`.
6. Puerto: `1521`.
7. Selecciona conexión por nombre de servicio e indica `FREEPDB1`.
8. Pulsa **Probar**. Si aparece el estado de éxito, pulsa **Conectar**.

La captura 3 muestra la conexión preparada; no se debe confundir el botón **Probar** con una prueba de ejecución de los scripts.

## 4. Apartado 2: creación de tablespaces

Un *tablespace* es una unidad lógica de almacenamiento de Oracle. Las tablas y otros objetos de un esquema pueden almacenarse en el tablespace asignado al usuario.

En las capturas y en el historial de trabajo se documentan dos tablespaces:

- `TS_DIETAGANADERA`
- `TS_HOSPITAL`

Durante la práctica se trabajó dentro de la PDB `FREEPDB1`. Los ficheros de datos utilizados fueron:

- `/opt/oracle/oradata/FREE/FREEPDB1/ts_dietaganadera01.dbf`
- `/opt/oracle/oradata/FREE/FREEPDB1/ts_hospital01.dbf`

Se configuraron con tamaño inicial de 100 MB, crecimiento automático de 10 MB y máximo de 500 MB.

### 4.1. Sentencias utilizadas

Conectado como un usuario con privilegios suficientes (en esta práctica se concedió el privilegio a `APP` y se trabajó con una cuenta administrativa), la estructura de las sentencias es:

```sql
CREATE TABLESPACE TS_DIETAGANADERA
DATAFILE '/opt/oracle/oradata/FREE/FREEPDB1/ts_dietaganadera01.dbf'
SIZE 100M
AUTOEXTEND ON NEXT 10M MAXSIZE 500M;

CREATE TABLESPACE TS_HOSPITAL
DATAFILE '/opt/oracle/oradata/FREE/FREEPDB1/ts_hospital01.dbf'
SIZE 100M
AUTOEXTEND ON NEXT 10M MAXSIZE 500M;
```

Explicación:

- `CREATE TABLESPACE`: crea el espacio lógico.
- `DATAFILE`: indica la ruta del fichero físico.
- `SIZE 100M`: tamaño inicial.
- `AUTOEXTEND ON`: permite que el fichero crezca automáticamente.
- `NEXT 10M`: cada ampliación automática será de 10 MB.
- `MAXSIZE 500M`: limita el crecimiento a 500 MB.

La captura 4 muestra la ventana de creación del tablespace `TS_DIETAGANADERA` en SQL Developer. La captura 7 muestra la pestaña de propiedades del tablespace `TS_HOSPITAL`.

Para comprobar el estado desde SQL:

```sql
SELECT TABLESPACE_NAME, STATUS
FROM DBA_TABLESPACES
WHERE TABLESPACE_NAME IN ('TS_DIETAGANADERA', 'TS_HOSPITAL')
ORDER BY TABLESPACE_NAME;
```

El resultado esperado es que aparezcan ambos tablespaces con estado `ONLINE`. Esta comprobación requiere permisos para consultar la vista `DBA_TABLESPACES`.

### 4.2. Privilegios para crear tablespaces

En la práctica, `APP` inicialmente no tenía el privilegio necesario para crear tablespaces. Se concedió desde una sesión administrativa:

```sql
GRANT CREATE TABLESPACE TO APP;
```

Después se concedió `DBA` a `APP` para poder continuar con las operaciones administrativas:

```sql
GRANT DBA TO APP;
```

**Nota:** `DBA` es un rol muy amplio. Se utilizó para avanzar en el entorno de prácticas, pero en una instalación real es mejor conceder únicamente los privilegios concretos que necesita cada cuenta.

## 5. Apartado 3: qué tablas puede ver SYS

`SYS` es el propietario del diccionario de datos de Oracle y tiene acceso a información administrativa del sistema. No hay que confundir las tablas del diccionario con las tablas de las aplicaciones `DIETAGANADERA` y `HOSPITAL`.

Para consultar objetos visibles desde una sesión administrativa, se pueden usar las vistas del diccionario. Por ejemplo:

```sql
SELECT OWNER, TABLE_NAME
FROM DBA_TABLES
WHERE OWNER IN ('SYS', 'SYSTEM')
ORDER BY OWNER, TABLE_NAME;
```

Para ver los objetos propios de la sesión conectada:

```sql
SELECT TABLE_NAME
FROM USER_TABLES
ORDER BY TABLE_NAME;
```

Y para consultar tablas accesibles para el usuario actual:

```sql
SELECT OWNER, TABLE_NAME
FROM ALL_TABLES
ORDER BY OWNER, TABLE_NAME;
```

Diferencia entre las vistas:

- `USER_TABLES`: tablas propiedad del usuario conectado.
- `ALL_TABLES`: tablas a las que el usuario tiene acceso.
- `DBA_TABLES`: tablas de toda la base de datos; requiere privilegios administrativos.

La captura 11 es una captura de resultados/listado de objetos en SQL Developer. Para que el apartado quede demostrado en la entrega, conviene acompañarla de una consulta ejecutada y de la salida correspondiente, indicando expresamente con qué usuario se ha abierto la conexión.

## 6. Apartado 4: usuarios de cada base de datos y conexiones

### 6.1. Usuarios y tablespaces por defecto

En el trabajo se crearon estos usuarios:

- `DIETAGANADERA`, con tablespace por defecto `TS_DIETAGANADERA`.
- `HOSPITAL`, con tablespace por defecto `TS_HOSPITAL`.

Las capturas 6 y 8 contienen las sentencias de creación y concesión de privilegios. La estructura utilizada es:

```sql
CREATE USER DIETAGANADERA
IDENTIFIED BY "una_contraseña_segura"
DEFAULT TABLESPACE TS_DIETAGANADERA
TEMPORARY TABLESPACE TEMP
QUOTA UNLIMITED ON TS_DIETAGANADERA;

CREATE USER HOSPITAL
IDENTIFIED BY "otra_contraseña_segura"
DEFAULT TABLESPACE TS_HOSPITAL
TEMPORARY TABLESPACE TEMP
QUOTA UNLIMITED ON TS_HOSPITAL;
```

`DEFAULT TABLESPACE` indica dónde se guardarán por defecto los objetos del usuario. `TEMPORARY TABLESPACE` señala el espacio temporal. `QUOTA UNLIMITED` permite al usuario utilizar sin límite de cuota ese tablespace.

Las capturas muestran una contraseña de ejemplo escrita directamente en el editor. No la reutilices: introduce una contraseña propia y no la incluyas en el documento final.

### 6.2. Privilegios concedidos

Las capturas muestran que se concedieron estos privilegios a cada usuario:

```sql
GRANT CREATE SESSION,
      CREATE TABLE,
      CREATE VIEW,
      CREATE SEQUENCE,
      CREATE PROCEDURE,
      CREATE TRIGGER,
      CREATE SYNONYM
TO DIETAGANADERA;

GRANT CREATE SESSION,
      CREATE TABLE,
      CREATE VIEW,
      CREATE SEQUENCE,
      CREATE PROCEDURE,
      CREATE TRIGGER,
      CREATE SYNONYM
TO HOSPITAL;
```

- `CREATE SESSION`: permite conectarse.
- `CREATE TABLE`: crear tablas.
- `CREATE VIEW`: crear vistas.
- `CREATE SEQUENCE`: crear secuencias.
- `CREATE PROCEDURE`: crear procedimientos.
- `CREATE TRIGGER`: crear disparadores.
- `CREATE SYNONYM`: crear sinónimos.

### 6.3. Conexiones en SQL Developer

La captura 9 muestra conexiones guardadas con nombres que identifican los esquemas de dieta y hospital. Para crear las conexiones:

1. Abre el panel **Conexiones**.
2. Crea una conexión nueva para `DIETAGANADERA`.
3. Utiliza `localhost`, puerto `1521` y servicio `FREEPDB1`.
4. Introduce la contraseña que se asignó al usuario.
5. Pulsa **Probar** y después **Conectar**.
6. Repite el proceso para `HOSPITAL`.

### 6.4. Comprobar las tablas de cada usuario

Una vez conectado como `DIETAGANADERA`:

```sql
SELECT TABLE_NAME
FROM USER_TABLES
ORDER BY TABLE_NAME;
```

Repite la consulta conectado como `HOSPITAL`.

También puedes consultar el esquema desde una cuenta administrativa:

```sql
SELECT OWNER, TABLE_NAME
FROM DBA_TABLES
WHERE OWNER IN ('DIETAGANADERA', 'HOSPITAL')
ORDER BY OWNER, TABLE_NAME;
```

Las capturas 10 y 12 muestran el árbol de objetos y columnas de las conexiones de los dos esquemas. En la captura 10 se ven objetos del esquema de hospital, y en la 12 objetos del esquema de dieta ganadera.

### 6.5. Prueba de creación de tablas

Durante el trabajo se comprobó que los usuarios podían crear tablas. Se hicieron pruebas con `ANIMALES` y `PACIENTES`, se insertaron datos y después se eliminaron las tablas de prueba. Por tanto, esas tablas de prueba no deben darse por existentes al repetir la práctica.

Ejemplo de comprobación que puedes ejecutar conectado con cada usuario:

```sql
CREATE TABLE prueba_permisos (
    id NUMBER PRIMARY KEY,
    descripcion VARCHAR2(50)
);

INSERT INTO prueba_permisos (id, descripcion)
VALUES (1, 'Prueba de permisos');

SELECT * FROM prueba_permisos;

DROP TABLE prueba_permisos;
```

Si todo funciona, queda comprobado que la cuenta puede crear tablas, insertar, consultar y eliminar objetos propios.

## 7. Adaptación de los scripts de MariaDB a Oracle

### 7.1. Qué archivos se han podido revisar

Dentro del ZIP aparecen:

- `base_datos_oracle.sql`
- `dietaganadera_oracle.sql`

Los dos son scripts de Oracle. El propio encabezado de `base_datos_oracle.sql` dice “BASE DE DATOS DE CONSULTAS MEDICAS - ORACLE”. No aparece el script original de MariaDB, así que no sería correcto atribuirle al original sentencias exactas que no se han podido leer.

Sí se puede explicar qué decisiones de Oracle aparecen en los archivos entregados y por qué son necesarias al trasladar una base de datos desde MariaDB.

### 7.2. Tipos de datos

| Necesidad | Oracle que aparece en los scripts | Explicación |
|---|---|---|
| Texto de longitud variable | `VARCHAR2(n)` | Tipo de texto habitual de Oracle. |
| Números enteros o de precisión definida | `NUMBER(p)` / `NUMBER(p,s)` | Tipo numérico de Oracle. |
| Fecha | `DATE` | En Oracle `DATE` guarda fecha y hora hasta segundos. |
| Texto largo | `VARCHAR2(4000)` | Se utiliza en los campos `od_*` de la base ganadera. |
| Aproximación numérica | `FLOAT` | Aparece en pesos, costes y cantidades. |

En los scripts Oracle se observa, por ejemplo:

```sql
id_doctor NUMBER(10),
nombre VARCHAR2(50) NOT NULL,
f_nacimiento DATE NOT NULL
```

y en el script ganadero:

```sql
cod_animal NUMBER(4),
tipo_animal VARCHAR2(100) NOT NULL,
peso FLOAT NOT NULL,
ano_nacimiento DATE NOT NULL
```

### 7.3. Fechas: uso de TO_DATE

Los scripts incluyen valores de fecha mediante `TO_DATE`, por ejemplo:

```sql
TO_DATE('02-03-2012', 'DD-MM-YYYY')
```

y:

```sql
TO_DATE('2000-02-29', 'YYYY-MM-DD')
```

La máscara indica cómo debe interpretarse el texto. Esto evita depender del formato de fecha que tenga configurada la sesión de Oracle.

### 7.4. Inserciones múltiples: INSERT ALL y DUAL

En `base_datos_oracle.sql` hay grupos de inserciones con esta forma:

```sql
INSERT ALL
  INTO via (cod_via, tipo_via, nom_via, numero, puerta)
  VALUES (1, 'Calle', 'Sant Roc', 44, '2')
  INTO via (cod_via, tipo_via, nom_via, numero, puerta)
  VALUES (2, 'Calle', 'Catarroja', 32, '7')
SELECT 1 FROM DUAL;
```

`INSERT ALL` es una construcción de Oracle para insertar varias filas en una misma sentencia. `DUAL` es una tabla especial de una sola fila que se utiliza en este patrón como origen de la sentencia.

En el script de dieta ganadera, en cambio, aparecen muchas sentencias `INSERT INTO ... VALUES (...)` individuales. Los dos formatos son válidos en Oracle.

### 7.5. Claves foráneas compuestas

El script médico define `cp_poblacion` con una clave primaria compuesta:

```sql
CONSTRAINT pk_cp_poblacion
PRIMARY KEY (codigo_postal, poblacion)
```

Después `paciente` incluye las dos columnas para poder crear la clave foránea compuesta:

```sql
CONSTRAINT fk_paciente_cp_poblacion
FOREIGN KEY (cod_post, poblacion)
REFERENCES cp_poblacion(codigo_postal, poblacion)
```

El comentario del propio script indica que `POBLACION` se incluye en `PACIENTE` para poder referenciar ambas columnas. Es una adaptación estructural visible en el archivo Oracle, no una suposición.

### 7.6. Orden de creación e inserción

Las tablas que tienen claves foráneas dependen de otras tablas. Por eso primero se crean las tablas y después se insertan los datos en un orden que respete las relaciones.

En el script ganadero, por ejemplo, `animal_nutriente` depende de `animal` y `nutriente`; `alimento_dieta_toma` depende de `dieta`, `alimento` y `toma`. Si se insertan filas en las tablas dependientes antes de que existan sus filas referenciadas, Oracle puede devolver un error de integridad referencial.

### 7.7. Observaciones importantes de los scripts entregados

- El enunciado propone nombres de tablas con prefijo `t_`, pero los scripts entregados crean tablas como `animal`, `alimento`, `doctor`, `paciente`, etc. No se ha añadido el prefijo automáticamente; si el profesor exige esa nomenclatura, habría que renombrar los objetos o adaptar los scripts antes de ejecutarlos.
- En `base_datos_oracle.sql` las inserciones de `medicamento` están comentadas. El propio script dice que los nombres de los medicamentos no estaban incluidos y deja dos `INSERT` de ejemplo comentados.
- `paciente_medicamento_tratamiento` y `medicamento_sintoma` tienen claves foráneas hacia `medicamento`. Si se quieren insertar filas en esas tablas, primero deben existir los medicamentos referenciados.
- `dietaganadera_oracle.sql` empieza borrando filas con `DELETE FROM ...`. Esto significa que está pensado para recargar datos en tablas existentes, no para ejecutarlo a ciegas en cualquier esquema. Hay que asegurarse de estar conectado con el usuario correcto y de entender el efecto antes de repetirlo.
- En `dietaganadera_oracle.sql` el orden de los `DELETE` va primero a las tablas dependientes y luego a las tablas principales, lo cual respeta las claves foráneas.
- Los scripts usan nombres de tabla sin el prefijo `t_`, aunque la consigna lo propone como ejemplo de nomenclatura.

## 8. Apartado 5: informes automáticos de Oracle

Oracle registra información de diagnóstico y rendimiento. No todos los informes se generan o están disponibles igual en todas las ediciones y configuraciones. En Oracle Database Free puede haber limitaciones para ciertas funciones de diagnóstico y licenciamiento; no se debe asumir que AWR, ADDM o ASH están habilitados por el simple hecho de tener Oracle instalado.

### 8.1. ADR: repositorio de diagnóstico automático

Oracle utiliza el *Automatic Diagnostic Repository* (ADR) para almacenar información de diagnóstico. Se puede consultar su ubicación desde SQL:

```sql
SELECT NAME, VALUE
FROM V$DIAG_INFO
ORDER BY NAME;
```

Entre las entradas pueden aparecer rutas para:

- `Diag Trace`: trazas y archivos de alerta en formato de texto.
- `Diag Alert`: ubicación del registro de alertas XML.
- `Diag Incident`: ficheros asociados a incidentes.
- `Diag Cdump`: volcados de memoria.
- `Default Trace File`: ruta del fichero de traza de la sesión o proceso actual.

Durante la práctica se consultó `V$DIAG_INFO` y apareció esta ruta para `Diag Incident`:

```text
/opt/oracle/diag/rdbms/free/FREE/incident
```

Esa ruta pertenece al sistema de archivos del contenedor Docker, no a una carpeta normal de Windows. Para inspeccionarla desde el host se puede usar:

```bash
docker exec -it oracle-db bash
```

Y dentro del contenedor:

```bash
ls -lah /opt/oracle/diag/rdbms/free/FREE/incident
```

Si se quiere salir:

```bash
exit
```

### 8.2. Alert log

El *alert log* registra eventos importantes de la instancia: arranque y parada, errores, incidencias, cambios relevantes y mensajes de diagnóstico.

Para localizarlo, consulta:

```sql
SELECT NAME, VALUE
FROM V$DIAG_INFO
WHERE NAME IN ('Diag Trace', 'Diag Alert');
```

En ADR, los ficheros de alerta pueden encontrarse en la carpeta de alertas del repositorio. En el entorno de la práctica, la ruta exacta debe obtenerse de la consulta, no deducirse de memoria.

### 8.3. Incidentes y trazas

Los incidentes se relacionan con errores graves o problemas que Oracle diagnostica y para los que puede crear ficheros de incidente. Las trazas contienen información técnica de procesos o sesiones para investigar errores y rendimiento.

Se intentó consultar `V$DIAG_INCIDENT` con una columna `PROBLEM_KEY`, pero Oracle devolvió `ORA-00904: "PROBLEM_KEY": invalid identifier`. Eso significa que esa columna no está disponible con ese nombre en la vista consultada en esa instalación. No se debe presentar esa consulta como una consulta que funcionó.

Para ver las columnas que realmente expone la vista:

```sql
SELECT COLUMN_NAME
FROM ALL_TAB_COLUMNS
WHERE TABLE_NAME = 'V_$DIAG_INCIDENT'
ORDER BY COLUMN_ID;
```

También se puede inspeccionar una muestra:

```sql
SELECT *
FROM V$DIAG_INCIDENT;
```

La estructura puede variar según la versión. Primero se comprueban las columnas y después se prepara la consulta con los nombres reales.

### 8.4. AWR, ASH y ADDM

- **AWR (Automatic Workload Repository):** recopila estadísticas de rendimiento en intervalos y permite comparar la actividad de la base de datos a lo largo del tiempo.
- **ASH (Active Session History):** recoge muestras de sesiones activas para investigar esperas y actividad.
- **ADDM (Automatic Database Diagnostic Monitor):** analiza datos de rendimiento y propone posibles causas o recomendaciones.

Estas herramientas están sujetas a disponibilidad y condiciones de licencia. En una práctica con Oracle Free no se debe afirmar que se han generado informes AWR/ASH/ADDM si no se ha demostrado en la instalación. En el documento conviene distinguir entre explicar para qué sirven y demostrar que se han podido ejecutar.

## 9. Apartado 6: archivos de salida con SPOOL

`SPOOL` es un comando de SQL*Plus que guarda en un fichero lo que SQL*Plus muestra durante una sesión, incluidos resultados y, según la configuración, comandos y mensajes.

La forma general documentada por la ayuda de SQL*Plus es:

```sql
SPOOL [nombre_fichero[.ext] [CREATE | REPLACE | APPEND] | OFF | OUT]
```

El fichero `spool.ext` incluido en el ZIP contiene una salida extensa de la ayuda de SQL*Plus. En ella aparece la descripción de `SPOOL` y las opciones `CREATE`, `REPLACE`, `APPEND`, `OFF` y `OUT`. Al final se ve el comando `SPOOL spool.ext APPEND`.

### 9.1. Pruebas recomendadas

Ejecuta estas pruebas desde una sesión de SQL*Plus. SQL Developer también permite ejecutar scripts, pero el comando SPOOL es propio del entorno SQL*Plus y su comportamiento depende del modo de ejecución.

**Crear un fichero nuevo:**

```sql
SPOOL prueba_spool.txt CREATE
SELECT SYSDATE FROM DUAL;
SPOOL OFF
```

`CREATE` crea el fichero y falla si ya existe un fichero con ese nombre.

**Reemplazar un fichero:**

```sql
SPOOL prueba_spool.txt REPLACE
SELECT USER FROM DUAL;
SPOOL OFF
```

`REPLACE` crea el fichero o sustituye su contenido si ya existía.

**Añadir contenido al final:**

```sql
SPOOL prueba_spool.txt APPEND
SELECT TABLE_NAME FROM USER_TABLES ORDER BY TABLE_NAME;
SPOOL OFF
```

`APPEND` añade la nueva salida al final del fichero existente.

**Detener la captura:**

```sql
SPOOL OFF
```

Cierra el fichero de salida. Conviene ejecutar `SPOOL OFF` al terminar cada prueba para que el fichero quede cerrado correctamente.

### 9.2. Consultar el contenido

Desde SQL*Plus se puede volver al sistema operativo con `HOST` o abrir la carpeta donde se guardó el fichero. Si se ejecuta SQL*Plus dentro del contenedor, el fichero se crea en el directorio de trabajo de ese proceso, salvo que se indique una ruta absoluta.

Para que el fichero quede en una ruta fácil de localizar, especifica una ruta completa que exista y en la que el usuario tenga permiso de escritura.

### 9.3. Qué demuestra `spool.ext`

El fichero adjunto muestra la ayuda de SQL*Plus con la definición del comando `SPOOL`:

```text
Stores query results in a file, or optionally sends the file to a printer.
SPOOL [file_name[.ext] [CREATE | REPLACE | APPEND] | OFF | OUT]
```

También termina con la instrucción:

```sql
SQL> SPOOL spool.ext APPEND
```

Por tanto, la evidencia del ZIP demuestra que se consultó la ayuda de SQL*Plus y que se escribió una instrucción `SPOOL ... APPEND`. No contiene por sí sola una colección de cuatro archivos de prueba distintos. Si la entrega exige demostrar cada opción, realiza las pruebas anteriores y añade las salidas obtenidas.

## 11. Anexo de evidencias: las 15 capturas originales

Se incluyen todas las imágenes originales del ZIP, sin recortar ni sustituir. Se colocan aquí también para asegurar que ninguna evidencia quede fuera aunque no se pueda asociar con total seguridad a un único paso.

### Captura 1 — compose.yml

![Captura 1: compose.yml](1.png)

Se ve el archivo Compose con la imagen Oracle Free 23 slim, el contenedor `oracle-db`, el puerto 1521, las variables de entorno, el volumen persistente y el healthcheck.

### Captura 2 — contenedor en ejecución

![Captura 2: docker ps](2.png)

La terminal muestra el contenedor Oracle, la imagen y el mapeo del puerto 1521.

### Captura 3 — conexión de SQL Developer

![Captura 3: conexión SQL Developer](3.png)

Ventana de conexión con usuario `app`, host `localhost`, puerto `1521` y servicio `FREEPDB1`.

### Captura 4 — creación de tablespace

![Captura 4: creación de tablespace](4.png)

Ventana de SQL Developer para crear el tablespace `TS_DIETAGANADERA`.

### Captura 5 — concesión del rol DBA

![Captura 5: GRANT DBA](5.png)

Sentencia `GRANT DBA TO APP;` en el editor de SQL Developer.

### Captura 6 — creación de usuarios

![Captura 6: CREATE USER](6.png)

Sentencias de creación de `DIETAGANADERA` y `HOSPITAL`, con tablespace por defecto, tablespace temporal y cuota ilimitada.

### Captura 7 — propiedades de tablespace

![Captura 7: propiedades de TS_HOSPITAL](7.png)

Vista de propiedades del tablespace `TS_HOSPITAL` en SQL Developer.

### Captura 8 — privilegios de los usuarios

![Captura 8: GRANT CREATE](8.png)

Sentencias que conceden permisos de sesión, tabla, vista, secuencia, procedimiento, trigger y sinónimo a ambos usuarios.

### Captura 9 — conexiones guardadas

![Captura 9: conexiones Oracle](9.png)

Panel de conexiones con esquemas de dieta ganadera y hospital.

### Captura 10 — objetos del esquema hospital

![Captura 10: tablas de hospital](10.png)

Árbol de objetos de la conexión de hospital y detalle de columnas de una tabla de tratamiento.

### Captura 11 — listado de objetos

![Captura 11: listado de objetos](11.png)

Captura de un listado de resultados/objetos en SQL Developer. La imagen se conserva como evidencia; para que el resultado sea reproducible debe acompañarse de la consulta SQL usada y del usuario conectado.

### Captura 12 — objetos del esquema de dieta

![Captura 12: tablas de dieta ganadera](12.png)

Árbol de tablas del esquema de dieta ganadera y detalle de columnas.

### Captura 13 — consulta de alimentos

![Captura 13: SELECT de alimento](13.png)

Consulta `SELECT * FROM alimento` y resultado con los alimentos cargados.

### Captura 14 — consulta de metadatos y SPOOL

![Captura 14: consulta SQL y salida](14.png)

Se observa una consulta de metadatos sobre columnas y una salida de script en SQL Developer. La imagen se incluye aunque no permite reconstruir por sí sola todas las opciones de SPOOL.

### Captura 15 — prueba de salida e informe

![Captura 15: salida de SQL Developer](15.png)

Captura de SQL Developer con una ventana de salida/archivo y resultados de consulta. Se conserva íntegra como evidencia adicional.
