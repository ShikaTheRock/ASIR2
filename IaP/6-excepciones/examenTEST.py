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
            print("Error nigga:", error)

cargar_estado(".gitmodules")