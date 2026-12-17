## Excepciones

# ValueError	Tipo correcto, valor imposible:	int("hola")
# TypeError	Tipo incorrecto:	1 + "a"
# ZeroDivisionError	Dividir entre cero:	10 / 0
# KeyError	La clave no existe en el diccionario:	d["apellido"]
# IndexError	Índice fuera de rango:	lista[10]
# FileNotFoundError	Abrir para leer algo que no existe:	open("no.txt")


try:
    n = int(input("Número: "))    # código que puede fallar
    r = 10 / n
except ValueError:
    print("Eso no es un número")
except ZeroDivisionError:
    print("No se puede dividir por cero")
except Exception as e:            # cualquier otro error, SIEMPRE el último
    print(f"Error: {e}")
else:
    print(r)                      # solo si NO hubo error
finally:
    print("Fin")                  # se ejecuta SIEMPRE

## Raise

while True:
    try:
        cantidad = int(input("Cantidad: "))
        if cantidad <= 0:
            raise ValueError("Debe ser positiva")
        break                      # todo bien, salimos
    except ValueError as e:
        print(f"[ERROR] {e}")

## Ficheros
# Modo	Hace	                        Si no existe
# "r"	Lee	                            Da FileNotFoundError
# "w"	Escribe borrando lo anterior	Lo crea
# "a"	Añade al final	                Lo crea

with open("f.txt", "w", encoding="utf-8") as f:   # with cierra el fichero solo
    f.write("Hola\n")              # el \n lo pones tú

with open("f.txt", "r", encoding="utf-8") as f:
    contenido = f.read()           # todo en un string

with open("f.txt", "r", encoding="utf-8") as f:
    for linea in f:                # línea a línea
        print(linea.strip())       # quita el \n

# Para guardar y recuperar un diccionario: f.write(str(estado)) y estado = eval(f.read()).