# Team Number: Team 3
# Game Name: Connect Four
# Students: Julian David Campos Alvarado, Juan Camilo Mora Barrera, Ivan Andres Peñaloza Quintero

"""
main.py - Punto de entrada del proyecto.

Crea el oponente (IA), el juego y la interfaz, y arranca el bucle principal.
"""

from config import AMARILLO, ROJO
from ia_dyv import OponenteIA
from juego import Juego
from ui_pygame import Interfaz


# ------------------------- arranque
def main() -> None:
    # La IA recibe la dificultad con el mismo valor que espera ia_dyv.py:
    # "facil", "media" o "dificil".
    ia = OponenteIA(jugador=AMARILLO, dificultad="media")
    juego = Juego(ia=ia, turno_inicial=ROJO)
    interfaz = Interfaz(juego)
    interfaz.bucle_principal()


if __name__ == "__main__":
    main()
