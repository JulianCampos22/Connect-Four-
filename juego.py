# Team Number: Team 3
# Game Name: Connect Four
# Students: Julian David Campos Alvarado, Juan Camilo Mora Barrera, Ivan Andres Peñaloza Quintero

"""
juego.py - Controlador de la partida y reglas de flujo de Connect Four.

Este archivo coordina por composicion el tablero y el oponente IA, gestionando
los turnos, la validacion de jugadas, la prioridad de victoria sobre empate en
la ficha 42 y el marcador acumulado, sin depender de la interfaz grafica.
"""

from enum import Enum
from typing import Dict, List, Optional, Tuple

from config import AMARILLO, COLUMNAS, ROJO
from ia_dyv import OponenteIA
from tablero import Tablero


# ------------------------------------------------------------- estados de partida
class EstadoJuego(Enum):
    """Estados posibles en el ciclo de vida de una partida de Connect Four."""

    JUGANDO = "JUGANDO"
    GANA_ROJO = "GANA_ROJO"
    GANA_AMARILLO = "GANA_AMARILLO"
    EMPATE = "EMPATE"


# ------------------------------------------------------------- controlador del juego
class Juego:
    """Gestiona el flujo de turnos, reglas de finalizacion, puntajes y colaboracion con la IA."""

    def __init__(
        self, ia: Optional[OponenteIA] = None, turno_inicial: int = ROJO
    ) -> None:
        """Crea una partida nueva configurando el oponente IA y quien mueve primero."""
        self.tablero: Tablero = Tablero()
        self.ia: OponenteIA = ia if ia is not None else OponenteIA(jugador=AMARILLO)
        self.turno_inicial: int = turno_inicial
        self.turno: int = turno_inicial
        self.estado: EstadoJuego = EstadoJuego.JUGANDO

        # Marcador acumulado entre rondas; se conserva al reiniciar el tablero.
        self.puntajes: Dict[int, int] = {ROJO: 0, AMARILLO: 0}

        # Datos de retroalimentacion consumidos por la interfaz grafica.
        self.mensaje: str = ""
        self.ultima_jugada: Optional[Tuple[int, int]] = None
        self.linea_ganadora: List[Tuple[int, int]] = []

    # ------------------------------------------------------------- gestion de partidas
    @staticmethod
    def oponente(jugador: int) -> int:
        """Devuelve el otro jugador (ROJO <-> AMARILLO)."""
        return AMARILLO if jugador == ROJO else ROJO

    def iniciar_partida(self, turno_inicial: Optional[int] = None) -> None:
        """Limpia el tablero y reinicia el estado de partida conservando los puntajes."""
        if turno_inicial is not None:
            self.turno_inicial = turno_inicial
        self.tablero = Tablero()
        self.turno = self.turno_inicial
        self.estado = EstadoJuego.JUGANDO
        self.mensaje = ""
        self.ultima_jugada = None
        self.linea_ganadora = []

    def reiniciar(self) -> None:
        """Reinicia la partida actual manteniendo el turno inicial y el marcador."""
        self.iniciar_partida(self.turno_inicial)

    # ------------------------------------------------------------- ejecucion de turnos
    def jugar_columna(self, c: int) -> bool:
        """Intenta soltar una ficha en la columna `c` y actualiza el estado del juego."""
        # Si la partida ya termino, ignora cualquier jugada adicional.
        if self.estado != EstadoJuego.JUGANDO:
            return False

        # Si la columna esta llena o fuera de rango, informa sin cambiar de turno.
        f = self.tablero.soltar_ficha(c, self.turno)
        if f == -1:
            if 0 <= c < COLUMNAS:
                self.mensaje = "Column full"
            else:
                self.mensaje = "Invalid column"
            return False

        self.mensaje = ""
        self.ultima_jugada = (f, c)

        # Prioriza la deteccion de victoria sobre el empate (clave en la ficha 42).
        if self.tablero.hay_cuatro_en_linea(f, c):
            self.linea_ganadora = self.tablero.celdas_ganadoras(f, c)
            self.puntajes[self.turno] += 1
            if self.turno == ROJO:
                self.estado = EstadoJuego.GANA_ROJO
                self.mensaje = "CONGRATULATIONS! You have won the game!"
            else:
                self.estado = EstadoJuego.GANA_AMARILLO
                self.mensaje = "Computer wins!"
        elif self.tablero.esta_lleno():
            self.estado = EstadoJuego.EMPATE
            self.mensaje = "It's a draw!"
        else:
            # Si la partida continua, cede el turno al oponente.
            self.turno = self.oponente(self.turno)

        return True

    def turno_ia(self) -> Optional[int]:
        """Solicita una columna a la IA y ejecuta su jugada cuando es su turno."""
        if self.estado != EstadoJuego.JUGANDO or self.turno != AMARILLO:
            return None
        # Evita llamar a la IA si el tablero ya se encuentra lleno.
        if self.tablero.esta_lleno():
            return None

        col = self.ia.elegir_movimiento(self.tablero)
        if col == -1:
            return None

        if self.jugar_columna(col):
            return col
        return None
