# Team Number: Team 3
# Game Name: Connect Four
# Students: Julian David Campos Alvarado, Juan Camilo Mora Barrera, Ivan Andres Peñaloza Quintero
"""
En este archivo está la parte de la IA: cómo evalúa el tablero y cómo decide
en qué columna jugar.

Se usa divide y vencerás en dos partes:

1. En evaluar_region se divide el tablero por columnas. Se revisa cada parte
   por separado y después se suman los resultados, incluyendo las jugadas que
   pasan de una mitad a la otra. Cuando quedan 3 columnas o menos, se llega
   al caso base y se evalúan esas columnas directamente.

2. En mejor_movimiento también se dividen las columnas posibles en dos grupos.
   Se prueba una jugada en cada columna y se comparan los resultados para
   quedarse con la que tenga el mejor puntaje.

La idea es que cada línea posible de cuatro fichas se evalúe una sola vez.
Así, al revisar todo el tablero, el resultado debe ser el mismo que si se
sumaran directamente los puntajes de las 69 ventanas y el peso de cada columna.

"""

import random
from collections import namedtuple

from config import FILAS, COLUMNAS, VACIO, DIRECCIONES, PESO_COLUMNA, rival_de

# ------------------------- valores que usa la IA
Ventana = namedtuple("Ventana", "celdas col_min col_max")

ANCHO_CASO_BASE = 3                   # regiones tan angostas son hojas
PUNTAJE_VICTORIA = 100000
TRES_PROPIO, TRES_RIVAL = 100, -120   # bloquear es un poco mas urgente
DOS_PROPIO, DOS_RIVAL = 10, -10
UNO_PROPIO, UNO_RIVAL = 1, -1
PENALIZACION_REGALAR_VICTORIA = 50000  # castigo por dejarle ganar al rival


# ------------------------- ventanas del tablero
def generar_ventanas():
    """Genera todas las combinaciones posibles de cuatro celdas seguidas."""
    ventanas = []
    for f in range(FILAS):
        for c in range(COLUMNAS):
            for d_fila, d_col in DIRECCIONES:
                f_fin, c_fin = f + 3 * d_fila, c + 3 * d_col
                if 0 <= f_fin < FILAS and 0 <= c_fin < COLUMNAS:
                    celdas = tuple((f + k * d_fila, c + k * d_col) for k in range(4))
                    cols = [celda[1] for celda in celdas]
                    ventanas.append(Ventana(celdas, min(cols), max(cols)))
    return ventanas


def _construir_particion(ventanas):
    """
    Organiza las ventanas para que cada una se revise una sola vez.

    Las verticales quedan guardadas por columna y las que cruzan de una
    mitad a la otra se guardan según la región donde se hace la división.
    """
    verticales = {c: [] for c in range(COLUMNAS)}
    cruce = {}

    def particionar(lo, hi):
        if hi - lo + 1 <= ANCHO_CASO_BASE:
            return
        mid = (lo + hi) // 2
        cruce[(lo, hi)] = [v for v in ventanas
                           if lo <= v.col_min and v.col_max <= hi
                           and v.col_min <= mid < v.col_max]
        particionar(lo, mid)
        particionar(mid + 1, hi)

    for v in ventanas:
        if v.col_min == v.col_max:
            verticales[v.col_min].append(v)
    particionar(0, COLUMNAS - 1)
    return verticales, cruce


VENTANAS = generar_ventanas()
VENTANAS_VERTICALES, VENTANAS_CRUCE = _construir_particion(VENTANAS)


# ------------------------- evaluación del tablero
def puntuar_ventana(tablero, ventana, ia):
    """Calcula qué tan buena es una línea de cuatro posiciones para la IA."""
    propias = rivales = 0
    grid = tablero.grid
    for f, c in ventana.celdas:
        v = grid[f][c]
        if v == ia:
            propias += 1
        elif v != VACIO:
            rivales += 1
    if propias and rivales:
        return 0                      # ventana muerta: nadie puede completarla
    if propias == 4:
        return PUNTAJE_VICTORIA
    if rivales == 4:
        return -PUNTAJE_VICTORIA
    if propias == 3:
        return TRES_PROPIO
    if rivales == 3:
        return TRES_RIVAL
    if propias == 2:
        return DOS_PROPIO
    if rivales == 2:
        return DOS_RIVAL
    if propias == 1:
        return UNO_PROPIO
    if rivales == 1:
        return UNO_RIVAL
    return 0


def evaluar_region(tablero, lo, hi, ia):
    """
    Evalúa las columnas indicadas usando divide y vencerás.

    Si quedan 3 columnas o menos, se calcula el puntaje directamente.
    Si hay más columnas, se divide la región en dos partes y luego se
    suman los resultados junto con las ventanas que cruzan la división.
    """
    if hi - lo + 1 <= ANCHO_CASO_BASE:
        puntaje = 0
        for c in range(lo, hi + 1):
            balance = 0
            for f in range(FILAS):
                v = tablero.grid[f][c]
                if v == ia:
                    balance += 1
                elif v != VACIO:
                    balance -= 1
            puntaje += PESO_COLUMNA[c] * balance
            for v in VENTANAS_VERTICALES[c]:
                puntaje += puntuar_ventana(tablero, v, ia)
        return puntaje

    mid = (lo + hi) // 2
    izquierda = evaluar_region(tablero, lo, mid, ia)
    derecha = evaluar_region(tablero, mid + 1, hi, ia)
    cruce = 0
    for v in VENTANAS_CRUCE[(lo, hi)]:
        cruce += puntuar_ventana(tablero, v, ia)
    return izquierda + derecha + cruce


def evaluar_tablero(tablero, ia):
    """Evalúa todo el tablero desde el punto de vista de la IA."""
    return evaluar_region(tablero, 0, COLUMNAS - 1, ia)


# ------------------------- elección de la jugada
def mejor_movimiento(tablero, lo, hi, ia):
    """
    Revisa las columnas posibles dividiéndolas en dos grupos.
    Devuelve el puntaje más alto y la columna donde se consigue.
    """
    if lo == hi:                                             # caso base
        if not tablero.columna_valida(lo):
            return float("-inf"), lo
        tablero.soltar_ficha(lo, ia)                         # probar la jugada
        puntaje = evaluar_tablero(tablero, ia)
        rival = rival_de(ia)
        for c in tablero.movimientos_validos():              # evitar dejar una victoria fácil al rival
            if tablero.puede_ganar(c, rival):
                puntaje -= PENALIZACION_REGALAR_VICTORIA
                break
        tablero.deshacer()                                   # dejar el tablero como estaba
        return puntaje, lo

    mid = (lo + hi) // 2                                     # dividir las columnas
    punt_izq, col_izq = mejor_movimiento(tablero, lo, mid, ia)
    punt_der, col_der = mejor_movimiento(tablero, mid + 1, hi, ia)
    if punt_izq > punt_der:                                  # comparar los resultados
        return punt_izq, col_izq
    if punt_der > punt_izq:
        return punt_der, col_der
    centro = COLUMNAS // 2                                   # si empatan, prefiere la columna del centro
    if abs(col_izq - centro) <= abs(col_der - centro):
        return punt_izq, col_izq
    return punt_der, col_der


def _negamax(tablero, profundidad, alfa, beta, jugador):
    """Busca varias jugadas hacia adelante para el nivel difícil."""
    movimientos = sorted(tablero.movimientos_validos(), key=lambda c: abs(c - COLUMNAS // 2))
    if not movimientos:
        return 0
    if profundidad == 0:
        return evaluar_tablero(tablero, jugador)
    mejor = float("-inf")
    rival = rival_de(jugador)
    for c in movimientos:
        fila = tablero.soltar_ficha(c, jugador)
        if tablero.hay_cuatro_en_linea(fila, c):
            valor = PUNTAJE_VICTORIA + profundidad          # es mejor ganar en menos movimientos
        else:
            valor = -_negamax(tablero, profundidad - 1, -beta, -alfa, rival)
        tablero.deshacer()
        if valor > mejor:
            mejor = valor
        if mejor > alfa:
            alfa = mejor
        if alfa >= beta:
            break
    return mejor


class OponenteIA:
    """Clase que controla las jugadas de la computadora según su dificultad."""

    PROB_ALEATORIA_FACIL = 0.40
    PROFUNDIDAD_DIFICIL = 4

    def __init__(self, jugador, dificultad="media", rng=None):
        self.jugador = jugador
        self.rival = rival_de(jugador)
        self.dificultad = dificultad
        self.rng = rng or random.Random()

    def elegir_movimiento(self, tablero):
        validos = tablero.movimientos_validos()
        if not validos:
            raise ValueError("no hay movimientos legales")
        if len(validos) == 1:
            return validos[0]

        for c in validos:                                    # primero revisa si puede ganar
            if tablero.puede_ganar(c, self.jugador):
                return c
        for c in validos:                                    # si no puede ganar, intenta bloquear al rival
            if tablero.puede_ganar(c, self.rival):
                return c

        if self.dificultad == "facil" and self.rng.random() < self.PROB_ALEATORIA_FACIL:
            return self.rng.choice(validos)
        if self.dificultad == "dificil":
            return self._movimiento_con_anticipacion(tablero, validos)
        return mejor_movimiento(tablero, 0, COLUMNAS - 1, self.jugador)[1]   # si no hay victoria ni bloqueo, usa divide y vencerás

    def _movimiento_con_anticipacion(self, tablero, validos):
        mejor_valor, mejor_col = float("-inf"), validos[0]
        for c in sorted(validos, key=lambda x: abs(x - COLUMNAS // 2)):
            fila = tablero.soltar_ficha(c, self.jugador)
            if tablero.hay_cuatro_en_linea(fila, c):
                valor = PUNTAJE_VICTORIA
            else:
                valor = -_negamax(tablero, self.PROFUNDIDAD_DIFICIL - 1,
                                  float("-inf"), float("inf"), self.rival)
            tablero.deshacer()
            if valor > mejor_valor:
                mejor_valor, mejor_col = valor, c
        return mejor_col