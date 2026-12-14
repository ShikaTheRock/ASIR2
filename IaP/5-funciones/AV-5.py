#!/bin/sh

#---FUNCTIONS---
def agregar_producto(catalogo, producto, cantidad, precio):
    print("a")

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

    if menuOption.isnumeric() == True:
        if menuOption == "1" :
            menu2producto = input("Producto: ")
            menu2cantidad = input("Cantidad: ")
            menu2precio = input("Precio: ")
            if menu2cantidad.isnumeric() == True:
                if menu2precio.isnumeric() == True:
                    print("ok")
            else:
                print("")
        elif menuOption == "2" :
            print("c")
        elif menuOption == "3" :
            print("d")
        else :
            print("That's a non valid input, it has to be a valid number")
            break
    else:
        print("That's a non valid input, it has to be a valid number")
        break


#------IGNORE------
#Over this stone i'll build my empire

# almacen={}
# chong=["a","b","c"]
# almacen["miguel"] = list(chong)
# print(almacen)


#------IGNORE------