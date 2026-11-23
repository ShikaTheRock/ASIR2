#!/bin/sh

#---FUNCTIONS---
def agregar_producto(catalogo, producto, cantidad, precio):
    if producto in catalogo:
        cantidadPrev=catalogo[producto][0]
        cantidadTotal=cantidad+cantidadPrev
        precioCantidad = [cantidadTotal, precio]

    else:
        precioCantidad = [cantidad, precio]
    catalogo[producto] = list(precioCantidad)
    print(catalogo)

def valor_total_inventario(catalogo):
#los resultados e todas las multiplicaciones [22.4, 66, 1000]
    totalValue=[]
    for op in catalogo:
        # print(op + " " + str(catalogo[op][0]) + " " + str(catalogo[op][1]))
        totalValue.append(catalogo[op][0] * catalogo[op][1])
    #El resultado de las sumas de las multiplicaciones en la lista de totalvalues
    res=0
    for op in totalValue:
        res=res+int(op)
    print(res)

#---VARIABLES---
almacen={}

while True:
    #---CODE---
    print("""=== GESTOR DE INVENTARIO ===
    1. Añadir producto
    2. Valor total inventario
    3. Salir
    """)

    menuOption = input("Elige opción: ")
# La respuesta es un numero??
    if menuOption.isnumeric() == True:
        # Opcion 1
        if menuOption == "1" :
            menu2producto = input("Producto: ")
            menu2cantidad = input("Cantidad: ")
            menu2precio = input("Precio: ")
            if menu2cantidad.isnumeric() == True:
                menu2cantidad=int(menu2cantidad)
                try:
                    precioFloat = float(menu2precio)
                    agregar_producto(almacen,menu2producto,menu2cantidad,menu2precio)
                except ValueError:
                    print("That's a non valid input, it has to be a valid number (Precio)")
            else:
                print("That's a non valid input, it has to be a valid number (Cantidad)")
        elif menuOption == "2" :
            valor_total_inventario(almacen)
        elif menuOption == "3" :
            print("Adios")
            break
        else :
            print("That's a non valid input, it has to be a valid number")
    else:
        print("That's a non valid input, it has to be a valid number")


#------IGNORE------
#Over this stone i'll build my empire

# Listas, tupllas y moviadas
# almacen={}
# chong=["a","b","c"]
# almacen["miguel"] = list(chong)
# print(almacen)

#Forma correcta de comprobar si es un numero
# valor = 42
# if isinstance(valor, (int, float, complex)) and not isinstance(valor, bool):
#     print("Es un número")


# En Python, los valores opcionales (o parámetros por defecto) se definen asignando un valor con el signo = dentro de la declaración de la función, de modo que si no se pasa ese argumento al llamar a la función, se usa el valor predeterminado.

# Sintaxis básica y reglas

# python
# def saludar(nombre, saludo="Hola"):
#     return f"{saludo}, {nombre}"

# saludar("Ana")            # "Hola, Ana"
# saludar("Ana", "Buenas")  # "Buenas, Ana"

#------IGNORE------