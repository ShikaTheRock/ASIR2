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
    
        # TODO: Rellenar la función para que imprima el saldo actual y la última fecha de modificación
        # obtener del diccionario los dos valores y mostrarlos... fijate en los nombres de las variables
        # posible error de claves... capturar y tratar mostrando una advertencia como la siguiente: 
        # [ADVERTENCIA] El diccionario de estado no tiene una de las claves a las que se intenta acceder.

    try:
        saldo = estado_dict["caja"]
        ultima_fecha = estado_dict["fecha_guardado"]

        print("\n===================================")
        print(f"[ESTADO ACTUAL] >>> Saldo en Caja: {saldo:.2f} €")
        print(f"[ULTIMA MODIFICACIÓN] >>> {ultima_fecha} €")
        print("===================================")
    except KeyError:
        print("[ADVERTENCIA] El diccionario de estado no tiene una de las claves a las que se intenta acceder.")
    
    
def registrar_log(mensaje):
    """
    Función de soporte: Escribe una entrada con timestamp en el fichero de log (modo append).
    """
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    linea = f"[{timestamp}] {mensaje}\n"

        #TODO: Rellenar la función para que abra el fichero en modo append y escriba la línea
        #Capturar posibles errores
    try: 
        with open(FICHERO_LOG, "a", encoding="utf-8") as f:
            f.write(linea)  
    except FileNotFoundError:
        print("El archivo no existe")
    except Exception as error:
        print("Error:", error)

# --- TAREA 1: CARGAR ESTADO Y ROBUSTEZ (OPCIÓN 1) ---
def cargar_estado(fichero):
    """
    Carga el estado de la cuenta desde el FICHERO_CUENTA. Usa excepciones.
    """

        # 1. Intenta abrir y leer el fichero
        # TODO: Abre el fichero, lee el contenido y almacena el resultado en la variale correspondiente
    try:
        with open(fichero, "r", encoding="utf-8") as f:
            contenido = f.read()
        # 2. Deserializa la cadena de texto en un diccionario usando eval()
        estado_cargado = eval(contenido)
    except Exception as error:
            print("Error:", error)
        # TODO: Maneja posibles excepciones. Si se produce alguna se debe devolver ESTADO_INICIAL, en caso de que todo haya ido bien se debe devolver el estado cargado.
        # Si el fichero no se encuentra se debe mostrar el mensaje: [INFO] Fichero no encontrado. Iniciando con saldo base de { caja_del_estado_inicial (valor guardado en el diccionario) } €.")
        # Si ocurrre otro error muestra: [ERROR] Error al cargar la información. Iniciando con saldo base de { caja_del_estado_inicial (valor guardado en el diccionario) } €.")
        # ten en cuenta que caja_del_estado_inicial se debe cargar del diccionario ESTADO_INICIAL, no es un valor fijo.

# --- TAREA 2: REALIZAR VENTA Y LOG (OPCIÓN 2) ---

def realizar_venta(estado):
    """
    Pide datos, actualiza el estado y registra el movimiento en el log.
    """
    
    while True:

           
            print("\n--- REGISTRO DE VENTA ---")
            # TODO: 
            # 1. Pedir precio y cantidad y guardar en variables como números. Captura Error de Valor si se introduce texto
            # 2.Comprobar que son valores positivos, en caso de que no lo sean lanzar una excepción de valor que se debe capturar y volver a iterar (continue)

            
            # Cálculo y actualización
            ingreso = precio * cantidad
           
           
            # TODO: Guarda en el diccionario "estado la cantidad incrementada con el ingreso (caja) y la fecha de guardado con el siguiente valor:datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")    
             
            
            
            # Registro de Movimiento
            mensaje_log = f"VENTA: Cantidad={cantidad}, Precio={precio:.2f}, Ingreso Total={ingreso:.2f}"
            
            # TODO: Llamar a la funcion registrar_log con el mensaje
            
            
            print(f"[TRANSACCIÓN] Ingreso registrado: +{ingreso:.2f} €.")
            return estado



# --- TAREA 3: VISUALIZAR HISTÓRICO (OPCIÓN 3) ---
def visualizar_historico(fichero_log):
    """
    Lee el FICHERO_LOG línea por línea y muestra su contenido.
    """
    print("\n--- HISTÓRICO DE MOVIMIENTOS ---")
    
        #TODO: Abrir el fichero con el historico de movimientos e imprimir linea a línea su contenido
        #Se deben capturar posibles errores
            #Si no se encuentra el fichero mostrar: [AVISO] El fichero de histórico no existe o está vacío.
            #Si ocurre otro error mostrar: [ERROR] Error de lectura del histórico: {mensaje_del_error}
        #Utilizar strip() para eliminar saltos de línea al mostrar cada línea leída

# --- TAREA 4: GUARDAR ESTADO (OPCIÓN 4) ---
def guardar_estado(estado_actual):
    """
    Guarda el estado actual en el FICHERO_CUENTA (sobrescribiendo).
    """
    #TODO: Implementar la función para guardar el estado actual en el fichero (representación string del diccionario (convertir))
    #Si todo va bien mostrar: [INFO] Estado de la cuenta guardado con éxito.
    #Capturar posibles errores. Mostrar: [ERROR] No se pudo guardar el estado
    
    
# --- TAREA 6 (RETO FINAL): REALIZAR SALIDA (OPCIÓN 5) ---
# Función añadida para el ejercicio extra de 2 puntos
#TODO: Implementar la función realizar_salida(estado) que registre una salida de dinero de la caja.
# La función pedirá al usuario la cantidad a retirar y el motivo de la retirada, y restar esa cantidad del total del estado
# actual de las cuentas. Además, se debe registrar una nueva entrada en el "log" o historial de movimientos,
# indicando que es una SALIDA, con el motivo, la cantidad y la fecha (con un formato similar al utilizado
# en las ventas.)
      
      
      
# --- TAREA 5: MENÚ PRINCIPAL E INTEGRACIÓN ---

def menu():
    """ Implementa el bucle principal, llama a las funciones y orquesta la visualización. """
    
    global ESTADO_ACTUAL # Permite modificar la variable global
    
    print("Cargado estado inicial.")
    
    # 1. TODO: Inicialización: Carga el estado inicial al ejecutar el programa (llamar a la función con el fichero correspondiente). El estado que se devuelva se debe guardar en la variable global ESTADO_ACTUAL
    
    # 2. TODO: Mostrar el estado recien cargado, (llamar a la funcion correspondiente)

   
    # 3. TODO:Mostrar menú y gestionar opciones de formna repetitiva hasta que se introduzca la opción de salir
    #   1. Cargar estado guardado
    #    2. Realizar venta
    #    3. Visualizar histórico
    #    4. Guardar estado y Salir
    # Para cada opción llamar a la función correspondiente y mostrar el estado actual después de cada operación (excepto al salir)
    # Contolar posibles errores en la selección del menú (debe ser un número entre 1 y 4) 
    
    
    
    
    
    
    
# Ejecución del programa
menu()