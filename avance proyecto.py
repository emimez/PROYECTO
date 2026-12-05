# Apocalipsis Zombie: juego de supervivencia en consola.
# El jugador explora durante varios dias, busca suministros y se enfrenta
# a zombies.

import os
import random
import time
from datetime import datetime

# Valores que no cambian durante el juego
ancho = 40
vida_maxima = 100

# Frases y opciones que se eligen al azar
frases_para_malos_resultados = [
    "No encontraste nada...",
    "Solo hay escombros.",
    "El lugar ya fue saqueado.",
    "Escuchas ruidos a lo lejos, mejor sigues caminando.",
]
frases_zombies = [
    "Un zombie te ataca!",
    "Un zombie sale de entre los autos!",
    "Escuchas un gruñido detras de ti... es un zombie!",
]
suministros = ["agua", "comida", "municion", "medicinas", "nada", "casa"]
eventos_casa = ["botiquin", "despensa", "zombie", "cama"]


# Imprime el texto letra por letra
def imprimir_lento(texto):
    for caracter in texto:
        print(caracter, end="", flush=True)
        time.sleep(0.05)
    print()


# Limpia la consola en Windows, Mac o Linux
def limpiar_pantalla():
    os.system("cls" if os.name == "nt" else "clear")


# Muestra un titulo centrado entre lineas de signos
def titulo(texto):
    print("=" * ancho)
    print((" " + texto.upper() + " ").center(ancho, "="))
    print("=" * ancho)


# Regresa una barra de vida como texto
def barra_vida(vida):
    llenos = vida // 10
    return "[" + "█" * llenos + "░" * (10 - llenos) + "] " + str(vida) + "%"


# Pide una respuesta hasta que sea una de las opciones validas
def leer_opcion(pregunta, opciones):
    respuesta = input(pregunta).strip().lower()
    while respuesta not in opciones:
        imprimir_lento("Opcion invalida. Escribe: " + " / ".join(opciones))
        respuesta = input(pregunta).strip().lower()
    return respuesta


# Pide el nombre del jugador y lo regresa con formato de titulo
def pedir_nombre():
    nombre = input("Escribe tu nombre: ").strip().title()
    while nombre == "" or not nombre.replace(" ", "").isalpha():
        nombre = input("Nombre invalido, escribe solo letras: ")
        nombre = nombre.strip().title()
    return nombre


# Evita que un recurso quede por debajo de cero
def asegurar_no_negativo(valor):
    return max(0, valor)


# Muestra la vida, el inventario y los zombies derrotados
def mostrar_estadisticas(nombre, vida, zombies, dias, inventario):
    print()
    titulo(f"{nombre} - Dia {dias}")
    imprimir_lento("Vida: " + barra_vida(vida))
    for recurso, cantidad in inventario.items():
        # .ljust(10, ".") rellena con puntos para alinear las cantidades
        imprimir_lento(recurso.capitalize().ljust(10, ".") + " "
                       + str(cantidad))
    imprimir_lento("Zombies derrotados: " + str(zombies))
    print("-" * ancho)


# Lo que pasa al entrar a una casa
def explorar_casa(vida, inventario):
    imprimir_lento("Entraste a la casa...")
    evento = random.choice(eventos_casa)
    if evento == "botiquin":
        inventario["medicinas"] += 2
        imprimir_lento("Encontraste un botiquin! +2 medicinas")
    elif evento == "despensa":
        inventario["comida"] += 15
        inventario["agua"] += 15
        imprimir_lento("Una despensa llena! +15 comida y +15 agua")
    elif evento == "zombie":
        vida -= 15
        imprimir_lento("Un zombie escondido te mordio! -15 de vida")
    else:
        vida = min(vida_maxima, vida + 10)
        imprimir_lento("Encontraste una cama y descansaste. +10 de vida")
    return vida


# Elige un hallazgo al azar y actualiza el inventario
def buscar_suministros(vida, inventario):
    suministro = random.choice(suministros)

    if suministro == "agua":
        inventario["agua"] += 10
        imprimir_lento("Encontraste agua! +10")
    elif suministro == "comida":
        inventario["comida"] += 10
        imprimir_lento("Encontraste comida! +10")
    elif suministro == "municion":
        inventario["municion"] += 5
        imprimir_lento("Encontraste municion! +5")
    elif suministro == "medicinas":
        inventario["medicinas"] += 1
        imprimir_lento("Encontraste medicinas! +1")
    elif suministro == "casa":
        imprimir_lento("Encontraste una casa abandonada.")
        decision = leer_opcion("Quieres entrar o pasar? ",
                               ["entrar", "pasar"])
        if decision == "entrar":
            vida = explorar_casa(vida, inventario)
        else:
            imprimir_lento("Decides seguir explorando.")
    else:
        imprimir_lento(random.choice(frases_para_malos_resultados))
    return vida


# Pelea o huida contra un zombie. Regresa la vida y los zombies
def ataque_zombie(vida, zombies, inventario):
    imprimir_lento(random.choice(frases_zombies))
    accion = leer_opcion("Atacar o huir? ", ["atacar", "huir"])

    if accion == "atacar" and inventario["municion"] >= 5:
        inventario["municion"] -= 5
        zombies += 1
        imprimir_lento("Disparaste al zombie! -5 municion")
    elif accion == "atacar":
        vida -= 20
        imprimir_lento("No tienes suficiente municion! Pierdes 20 de vida.")
    elif random.random() < 0.5:
        imprimir_lento("Huiste sin que te tocara!")
    else:
        vida -= 10
        imprimir_lento("Huiste, pero te alcanzo a rasguñar. -10 de vida")
    return vida, zombies


# Gasta comida y agua al final del dia. Regresa la vida
def terminar_dia(vida, inventario):
    inventario["comida"] -= 5
    inventario["agua"] -= 5
    vida -= 5  # cansancio del dia
    if inventario["comida"] < 0:
        vida -= 15
        imprimir_lento("No tienes comida, tienes hambre! -15 de vida")
    if inventario["agua"] < 0:
        vida -= 15
        imprimir_lento("No tienes agua, tienes sed! -15 de vida")

    for recurso in inventario:
        inventario[recurso] = asegurar_no_negativo(inventario[recurso])
    return asegurar_no_negativo(vida)


# Una partida completa, desde pedir el nombre hasta el game over
def jugar():
    limpiar_pantalla()
    titulo("Apocalipsis Zombie")
    fecha = datetime.now().strftime("%d/%m/%Y %H:%M")
    imprimir_lento("Partida iniciada: " + fecha)

    nombre = pedir_nombre()
    vida = vida_maxima
    inventario = {
        "comida": random.randint(10, 40),
        "agua": random.randint(10, 40),
        "municion": random.randint(10, 40),
        "medicinas": random.randint(1, 3),
    }
    dias, zombies = 1, 0

    while vida > 0:
        time.sleep(1)
        limpiar_pantalla()
        mostrar_estadisticas(nombre, vida, zombies, dias, inventario)

        if inventario["medicinas"] > 0 and vida < vida_maxima:
            usar = leer_opcion("Quieres usar una medicina? (si/no): ",
                               ["si", "no"])
            if usar == "si":
                inventario["medicinas"] -= 1
                vida = min(vida_maxima, vida + 20)
                imprimir_lento("Te curaste! +20 de vida -> "
                               + barra_vida(vida))

        vida = buscar_suministros(vida, inventario)

        time.sleep(1)
        if vida > 0 and random.choice([True, False]):
            vida, zombies = ataque_zombie(vida, zombies, inventario)

        vida = terminar_dia(vida, inventario)
        if vida > 0:
            dias += 1

    print()
    titulo("Game Over")
    imprimir_lento("Te quedaste sin vida...")
    imprimir_lento(f"{nombre}, sobreviviste {dias} dias y derrotaste "
                   f"{zombies} zombies.")


# Juega una partida y pregunta si se quiere repetir
def main():
    jugar()
    while leer_opcion("Deseas comenzar de nuevo? (si/no): ",
                      ["si", "no"]) == "si":
        jugar()
    imprimir_lento("Gracias por jugar! Hasta la proxima.")


if __name__ == "__main__":
    main()
