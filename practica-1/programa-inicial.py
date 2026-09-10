from validar_numero import operando_es_invalido
from resta import restar
from division import division
from multiplicacion import multiplicar
from suma import suma

print("Iniciando calculadora...")

print("Por favor ingrese la operación: ")
print(" Suma: +")
print("Resta: -")
print("Multiplicación: *")
print("División: /")

operador = input("")
operando_1 = input("Ingrese el primer número: ")
operando_2 = input("Ingrese el segundo número: ")


if operando_es_invalido(operando_1):
    print("El operando 1 es inválido: " + operando_1)
    exit(1)

if operando_es_invalido(operando_2):
    print("El operando 2 es inválido: " + operando_2)
    exit(1)

operando_1 = int(operando_1)
operando_2 = int(operando_2)
try:
    if operador == "+":
        resultado = suma(operando_1, operando_2)
    elif operador == "-":
        resultado = restar(operando_1, operando_2)
    elif operador == "*":
        resultado = multiplicar(operando_1, operando_2)
    elif operador == "/":
     resultado = division(operando_1, operando_2)
    else:
        print("Operador desconocido.")

    print("El resultado de la operación es: " + str(resultado))
except Exception as e:
    print(str(e))