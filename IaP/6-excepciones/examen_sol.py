import datetime

# --- CONFIGURACIÓN Y ESTADO INICIAL ---
ESTADO_INICIAL = {'caja': 500.00, 'fecha_guardado':"Inicial"} # Estado base al iniciar
FICHERO_CUENTA = "cuenta_actual.txt"
FICHERO_LOG = "historial_movimientos.log"
ESTADO_ACTUAL = ESTADO_INICIAL # Variable de trabajo global, se actualizará al inicio

# --- FUNCIONES DE SOPORTE Y VISUALIZACIÓN ---

def imprimir_estado_caja(estado_dict):
    """
    Función de soporte para imprimir el saldo actual de la cuenta de forma unificada.
    """
    try:
        # Se accede directamente a la clave 'caja' del diccionario de estado
        saldo = estado_dict['caja']
        ultima_fecha = estado_dict['fecha_guardado']
        
        print("\n===================================")
        print(f"[ESTADO ACTUAL] >>> Saldo en Caja: {saldo:.2f} €")
        print(f"[ULTIMA MODIFICACIÓN] >>> {ultima_fecha} €")
        print("===================================")
    except KeyError:
        print("\n[ADVERTENCIA] El diccionario de estado no tiene la clave 'caja' o 'fecha_guardado'.")
        


def registrar_log(mensaje):
    """
    Función de soporte: Escribe una entrada con timestamp en el fichero de log (modo append).
    """
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    linea = f"[{timestamp}] {mensaje}\n"
    try:
        # Usa el gestor de contexto para garantizar el cierre y el encoding
        with open(FICHERO_LOG, 'a', encoding='utf-8') as f:
            f.write(linea)

    except Exception as e:
        # Captura errores de E/S (ej. disco lleno o permisos)
        print(f"Error I/O al escribir en el log: {e}")


# --- TAREA 1: CARGAR ESTADO Y ROBUSTEZ (OPCIÓN 1) ---

def cargar_estado(fichero):
    """
    Carga el estado de la cuenta desde el FICHERO_CUENTA. Usa excepciones.
    """
    try:
        # 1. Intenta abrir y leer el fichero
        with open(fichero, 'r') as f:
            contenido = f.read()
            
        # 2. Deserializa la cadena de texto en un diccionario usando eval()
        estado_cargado = eval(contenido)
        
    except FileNotFoundError:
        # Error Específico: Si el fichero no existe, devuelve el estado inicial
        print(f"[INFO] Fichero '{fichero}' no encontrado. Iniciando con saldo base de {ESTADO_INICIAL['caja']:.2f} €.")
        return ESTADO_INICIAL
        
    except Exception as e:
        # Captura otros errores (ej. fichero vacío, corrupción de datos al usar eval)
        print(f"[ERROR] Error al cargar la cuenta: {e}. Iniciando con saldo base.")
        return ESTADO_INICIAL
        
    else:
        # 3. Éxito en la carga
        print(f"[INFO] Cuenta cargada con éxito desde {fichero}.")
        return estado_cargado

# --- TAREA 2: REALIZAR VENTA Y LOG (OPCIÓN 2) ---

def realizar_venta(estado):
    """
    Pide datos, actualiza el estado y registra el movimiento en el log.
    """
    
    
    while True:
        try:
            # Entrada Segura: Captura ValueError si se introduce texto
            print("\n--- REGISTRO DE VENTA ---")
            precio = float(input("Precio unitario: "))
            cantidad = int(input("Cantidad vendida: "))
            
            if precio <= 0 or cantidad <= 0:
                raise ValueError("El precio y la cantidad deben ser positivos.")
                continue

            # Cálculo y actualización
            ingreso = precio * cantidad
            estado['caja'] += ingreso
            estado['fecha_guardado'] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")    
            
            
            # Registro de Movimiento
            mensaje_log = f"VENTA: Cantidad={cantidad}, Precio={precio:.2f}, Ingreso Total={ingreso:.2f}"
            registrar_log(mensaje_log)
            
            print(f"[TRANSACCIÓN] Ingreso registrado: +{ingreso:.2f} €.")
            return estado

        except ValueError as e:
            print("[ERROR] Por favor, introduzca un valor numérico válido: ", e)
            
# --- TAREA 3: VISUALIZAR HISTÓRICO (OPCIÓN 3) ---

def visualizar_historico(fichero_log):
    """
    Lee el FICHERO_LOG línea por línea y muestra su contenido.
    """
    print("\n--- HISTÓRICO DE MOVIMIENTOS ---")
    try:
        # Lectura Segura: Captura FileNotFoundError
        with open(fichero_log, 'r', encoding='utf-8') as f:
            for linea in f:
                print(linea.strip()) # strip() para eliminar el salto de línea
        print("---------------------------------")
        
    except FileNotFoundError:
        print("[AVISO] El fichero de histórico no existe o está vacío.")
    except Exception as e:
        print(f"[ERROR] Error de lectura del log: {e}")

# --- TAREA 4: GUARDAR ESTADO (OPCIÓN 4) ---

def guardar_estado(estado_actual):
    """
    Guarda el estado actual en el FICHERO_CUENTA (sobrescribiendo).
    """
    try:
        # 1. Sobrescribe el fichero en modo 'w'
        with open(FICHERO_CUENTA, 'w') as f:
            # 2. Escribe la representación string del diccionario
            f.write(str(estado_actual))
        print(f"[INFO] Estado de la cuenta guardado con éxito en '{FICHERO_CUENTA}'.")
        # return estado_actual
        
    except Exception as e:
        print(f"[ERROR] No se pudo guardar el estado: {e}")
        #return estado_actual
    
    
    
# --- TAREA 6 (RETO FINAL): REALIZAR SALIDA (OPCIÓN 5) ---
# Función añadida para el ejercicio extra de 2 puntos
def realizar_salida(estado):
    """
    Registra una salida de dinero de la caja.
    """
    while True:
        try:
            print("\n--- REGISTRO DE SALIDA DE DINERO ---")
            cantidad = float(input("Cantidad a retirar: "))
            
            if cantidad <= 0:
                raise ValueError("La cantidad debe ser positiva.")
                continue
            
            # Comprobación opcional (no exigida pero recomendable): ¿Hay suficiente dinero?
            if cantidad > estado['caja']:
               raise ValueError(f"[ERROR] No hay suficiente saldo en caja ({estado['caja']:.2f} €).")
               continue

            motivo = input("Motivo de la retirada: ")

            # Actualización del estado
            estado['caja'] -= cantidad
            estado['fecha_guardado'] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            # Registro en Log
            mensaje_log = f"SALIDA: Cantidad={cantidad:.2f}, Motivo={motivo}"
            registrar_log(mensaje_log)
            
            print(f"[TRANSACCIÓN] Retirada registrada: -{cantidad:.2f} €.")
            return estado

        except ValueError as e:
            print("[ERROR] Por favor, introduzca una cantidad numérica válida: ", e)



# --- TAREA 5: MENÚ PRINCIPAL E INTEGRACIÓN ---

def menu():
    """ Implementa el bucle principal, llama a las funciones y orquesta la visualización. """
    
    global ESTADO_ACTUAL # Permite modificar la variable global
    
    # 1. Inicialización: Carga el estado inicial al ejecutar el programa
    print("Cargando estado inicial...")
    ESTADO_ACTUAL = cargar_estado(FICHERO_CUENTA)
    # 2. Muestra el estado recien cargado
    imprimir_estado_caja(ESTADO_ACTUAL) 

    while True:
        print("\n===============================")
        print("     EXAMEN UD2 - TIENDA")
        print("===============================")
        print("1. Cargar estado guardado")
        print("2. Realizar venta")
        print("3. Visualizar histórico")
        print("4. Guardar estado y Salir")
        print("5. Retirar Dinero (RETO FINAL)")
        print("===============================")
        
        try:
            opcion = int(input(f"\nQue opción escoges? "))
            
            if opcion == 1:
                # Cargar Estado y Visualizar
                ESTADO_ACTUAL = cargar_estado(FICHERO_CUENTA)
                imprimir_estado_caja(ESTADO_ACTUAL)
                
            elif opcion == 2:
                # Realizar Venta y Visualizar
                ESTADO_ACTUAL = realizar_venta(ESTADO_ACTUAL)
                imprimir_estado_caja(ESTADO_ACTUAL)
                
            elif opcion == 3:
                # Visualizar Histórico
                visualizar_historico(FICHERO_LOG)
                
            elif opcion == 4:
                # Guardar Estado y Salir
                guardar_estado(ESTADO_ACTUAL)
                imprimir_estado_caja(ESTADO_ACTUAL)
                print("\n¡Nos vemos! Programa finalizado.")
                break # Sale del bucle
            
            elif opcion == 5:
                # Tarea 6: Retirar Dinero
                ESTADO_ACTUAL = realizar_salida(ESTADO_ACTUAL)
                imprimir_estado_caja(ESTADO_ACTUAL)  
                  
            else:
                print("[ERROR] Opción no válida. Introduzca un número del 1 al 5.")

        except ValueError:
            print("[ERROR] Opción no válida. Debe introducir un número.")

# Ejecución del programa
menu()