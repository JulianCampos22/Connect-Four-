# Team Number: Team 3
# Game Name: Connect Four
# Students: Julian David Campos Alvarado, Juan Camilo Mora Barrera, Ivan Andres Peñaloza Quintero
"""
config.py - Constantes compartidas por todos los modulos.

este archivo maneja la organizacion general del proyecto con esto manejar una adecuada
separacion de modulos para manejar unas buenas practicas
"""

# ------------------------------------------------------------- tablero
FILAS = 6
COLUMNAS = 7

# Contenido de una celda. El humano es rojo y mueve primero por defecto;
# la computadora es AMARILLO.
VACIO = 0
ROJO = 1
AMARILLO = 2

# (d_fila, d_columna): horizontal, vertical, diagonal "\" y diagonal "/".
# Son las cuatro direcciones en las que se puede formar una linea de cuatro.
DIRECCIONES = ((0, 1), (1, 0), (1, 1), (1, -1))

# ------------------------------------------------------------- oponente
# Peso de cada columna en la evaluacion (columnas centrales participan en
# mas lineas de cuatro, por eso pesan mas). Indice = numero de columna 0..6.
PESO_COLUMNA = (3, 4, 5, 7, 5, 4, 3)

# ------------------------------------------------------------- colores (RGB)
COLOR_FONDO = (245, 247, 250)
COLOR_AZUL_OSCURO = (31, 58, 95)
COLOR_AZUL = (43, 91, 168)
COLOR_AZUL_CLARO = (220, 232, 247)
COLOR_TEXTO = (34, 48, 60)
COLOR_GRIS = (91, 103, 112)
COLOR_BLANCO = (255, 255, 255)
COLOR_NARANJA = (232, 113, 10)
COLOR_HUECO = (236, 240, 246)

COLOR_FICHA = {
    ROJO: (217, 58, 58),
    AMARILLO: (242, 194, 48),
}


def rival_de(jugador):
    """Devuelve el otro jugador (ROJO <-> AMARILLO)."""
    return AMARILLO if jugador == ROJO else ROJO