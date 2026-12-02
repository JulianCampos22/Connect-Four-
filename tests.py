# Team Number: Team 3
# Game Name: Connect Four
# Students: Julian David Campos Alvarado, Juan Camilo Mora Barrera, Ivan Andres Peñaloza Quintero

"""
tests.py - Suite de pruebas unitarias para Connect Four (Divide y Venceras).

Este archivo valida de manera automatizada las capas de configuracion, tablero,
reglas del juego e inteligencia artificial: particion exacta de las 69 ventanas,
equivalencia entre evaluar_region y la suma lineal, ejemplo de la seccion 3.2,
operaciones O(1), victorias, empates, reglas de urgencia e inmutabilidad de la IA.
"""

import sys
import unittest

from config import (
    AMARILLO,
    COLUMNAS,
    FILAS,
    PESO_COLUMNA,
    ROJO,
    VACIO,
    VENTANAS,
    VENTANAS_CRUCE,
    VENTANAS_VERTICALES,
)
from ia_dyv import OponenteIA
from juego import EstadoJuego, Juego
from tablero import Tablero


# ------------------------------------------------------------- particion y heuristica DyV
class TestConfiguracionYParticion(unittest.TestCase):
    """Verifica la precomputacion de las 69 ventanas y la evaluacion Divide y Venceras."""

    def test_conteo_ventanas_y_particion_dyv(self) -> None:
        """Comprueba los conteos exactos de VENTANAS, VENTANAS_CRUCE y hojas verticales."""
        self.assertEqual(len(VENTANAS), 69)
        self.assertEqual(len(VENTANAS_CRUCE[(0, 6)]), 36)
        self.assertEqual(len(VENTANAS_CRUCE[(0, 3)]), 12)
        self.assertEqual(len(VENTANAS_VERTICALES), COLUMNAS)
        for c in range(COLUMNAS):
            self.assertEqual(len(VENTANAS_VERTICALES[c]), 3)

        hoja_0_1 = sum(len(VENTANAS_VERTICALES[c]) for c in range(0, 2))
        hoja_2_3 = sum(len(VENTANAS_VERTICALES[c]) for c in range(2, 4))
        hoja_4_6 = sum(len(VENTANAS_VERTICALES[c]) for c in range(4, 7))
        self.assertEqual(hoja_0_1, 6)
        self.assertEqual(hoja_2_3, 6)
        self.assertEqual(hoja_4_6, 9)
        self.assertEqual(
            len(VENTANAS_CRUCE[(0, 6)])
            + len(VENTANAS_CRUCE[(0, 3)])
            + hoja_0_1
            + hoja_2_3
            + hoja_4_6,
            69,
        )

    def _evaluar_lineal(self, tablero: Tablero, ia: OponenteIA, jugador: int) -> int:
        """Referencia lineal que suma las 69 ventanas y el bono PESO_COLUMNA sin particion."""
        rival = ROJO if jugador == AMARILLO else AMARILLO
        total = 0
        for c in range(COLUMNAS):
            propias = sum(1 for f in range(FILAS) if tablero.grid[f][c] == jugador)
            rivales = sum(1 for f in range(FILAS) if tablero.grid[f][c] == rival)
            total += PESO_COLUMNA[c] * (propias - rivales)
        for v in VENTANAS:
            total += ia.puntuar_ventana(tablero, v, jugador)
        return total

    def test_evaluar_region_equivale_a_suma_lineal(self) -> None:
        """Valida que evaluar_region(0, 6) devuelve el mismo resultado exacto que la suma lineal."""
        ia = OponenteIA(jugador=AMARILLO, dificultad="Media")
        secuencias = [
            [],
            [3],
            [3, 1, 1, 3, 0, 4, 3],
            [3, 3, 2, 4, 2, 2, 5, 1, 0, 6, 4, 4, 1, 5, 3, 2],
            [0, 6, 1, 5, 2, 4, 3, 3, 2, 4, 1, 5, 0, 6, 3, 2, 4, 1],
        ]
        for seq in secuencias:
            tablero = Tablero()
            turno = ROJO
            for col in seq:
                tablero.soltar_ficha(col, turno)
                turno = AMARILLO if turno == ROJO else ROJO

            for jugador in (AMARILLO, ROJO):
                dyv = ia.evaluar_region(tablero, 0, COLUMNAS - 1, jugador)
                lineal = self._evaluar_lineal(tablero, ia, jugador)
                self.assertEqual(dyv, lineal)


# ------------------------------------------------------------- tablero y reglas del juego
class TestTableroYReglas(unittest.TestCase):
    """Verifica la fisica del tablero, deteccion de victorias, empates y marcador."""

    def test_ejemplo_seccion_3_2_anteproyecto(self) -> None:
        """Comprueba el ejemplo exacto de la seccion 3.2 (alturas, historial y turno)."""
        juego = Juego(turno_inicial=ROJO)
        for col in [3, 1, 1, 3, 0, 4, 3]:
            self.assertTrue(juego.jugar_columna(col))

        self.assertEqual(juego.tablero.alturas, [1, 2, 0, 3, 1, 0, 0])
        self.assertEqual(
            juego.tablero.historial,
            [(5, 3), (5, 1), (4, 1), (4, 3), (5, 0), (5, 4), (3, 3)],
        )
        self.assertEqual(juego.turno, AMARILLO)
        self.assertEqual(juego.estado, EstadoJuego.JUGANDO)

    def test_soltar_y_deshacer_o1(self) -> None:
        """Verifica gravedad O(1) al soltar fichas y restauracion completa al deshacer."""
        tablero = Tablero()
        f1 = tablero.soltar_ficha(3, ROJO)
        f2 = tablero.soltar_ficha(3, AMARILLO)
        self.assertEqual(f1, 5)
        self.assertEqual(f2, 4)
        self.assertEqual(tablero.alturas[3], 2)
        self.assertEqual(tablero.grid[5][3], ROJO)
        self.assertEqual(tablero.grid[4][3], AMARILLO)

        tablero.deshacer()
        self.assertEqual(tablero.alturas[3], 1)
        self.assertEqual(tablero.grid[4][3], VACIO)
        self.assertEqual(tablero.historial, [(5, 3)])

        tablero.deshacer()
        self.assertEqual(tablero.alturas[3], 0)
        self.assertEqual(tablero.grid[5][3], VACIO)
        self.assertEqual(tablero.historial, [])

        # Deshacer en tablero vacio no debe producir error.
        tablero.deshacer()
        self.assertEqual(tablero.historial, [])

    def test_rechazo_columna_llena_conserva_turno(self) -> None:
        """Comprueba que jugar en columna llena mantiene el turno y pone 'Column full'."""
        juego = Juego(turno_inicial=ROJO)
        for _ in range(FILAS):
            self.assertTrue(juego.jugar_columna(0))

        turno_antes = juego.turno
        self.assertFalse(juego.jugar_columna(0))
        self.assertEqual(juego.turno, turno_antes)
        self.assertEqual(juego.mensaje, "Column full")

    def test_victoria_horizontal(self) -> None:
        """Valida la deteccion de victoria horizontal."""
        juego = Juego(turno_inicial=ROJO)
        for col in [0, 0, 1, 1, 2, 2, 3]:
            juego.jugar_columna(col)
        self.assertEqual(juego.estado, EstadoJuego.GANA_ROJO)
        self.assertEqual(set(juego.linea_ganadora), {(5, 0), (5, 1), (5, 2), (5, 3)})

    def test_victoria_vertical(self) -> None:
        """Valida la deteccion de victoria vertical."""
        juego = Juego(turno_inicial=ROJO)
        for col in [2, 0, 2, 0, 2, 0, 2]:
            juego.jugar_columna(col)
        self.assertEqual(juego.estado, EstadoJuego.GANA_ROJO)
        self.assertEqual(set(juego.linea_ganadora), {(5, 2), (4, 2), (3, 2), (2, 2)})

    def test_victoria_diagonal_descendente(self) -> None:
        """Valida la deteccion de victoria en diagonal descendente (\\)."""
        tablero = Tablero()
        for _ in range(3):
            tablero.soltar_ficha(0, AMARILLO)
        tablero.soltar_ficha(0, ROJO)
        for _ in range(2):
            tablero.soltar_ficha(1, AMARILLO)
        tablero.soltar_ficha(1, ROJO)
        tablero.soltar_ficha(2, AMARILLO)
        tablero.soltar_ficha(2, ROJO)
        f = tablero.soltar_ficha(3, ROJO)
        self.assertTrue(tablero.hay_cuatro_en_linea(f, 3))
        self.assertEqual(
            set(tablero.celdas_ganadoras(f, 3)),
            {(2, 0), (3, 1), (4, 2), (5, 3)},
        )

    def test_victoria_diagonal_ascendente(self) -> None:
        """Valida la deteccion de victoria en diagonal ascendente (/)."""
        tablero = Tablero()
        tablero.soltar_ficha(0, ROJO)
        tablero.soltar_ficha(1, AMARILLO)
        tablero.soltar_ficha(1, ROJO)
        tablero.soltar_ficha(2, AMARILLO)
        tablero.soltar_ficha(2, AMARILLO)
        tablero.soltar_ficha(2, ROJO)
        for _ in range(3):
            tablero.soltar_ficha(3, AMARILLO)
        f = tablero.soltar_ficha(3, ROJO)
        self.assertTrue(tablero.hay_cuatro_en_linea(f, 3))
        self.assertEqual(
            set(tablero.celdas_ganadoras(f, 3)),
            {(5, 0), (4, 1), (3, 2), (2, 3)},
        )

    def test_linea_de_cinco_fichas(self) -> None:
        """Comprueba que celdas_ganadoras incluye las 5 celdas de una linea extendida."""
        tablero = Tablero()
        for c in (0, 1, 3, 4):
            tablero.soltar_ficha(c, ROJO)
        f = tablero.soltar_ficha(2, ROJO)
        celdas = tablero.celdas_ganadoras(f, 2)
        self.assertEqual(len(celdas), 5)
        self.assertEqual(set(celdas), {(5, 0), (5, 1), (5, 2), (5, 3), (5, 4)})

    def test_doble_linea_simultanea_sin_duplicados(self) -> None:
        """Verifica que una doble linea ganadora no duplique la celda de interseccion."""
        tablero = Tablero()
        # Horizontal en fila 2 y vertical en columna 3 cruzandose en (2, 3).
        for c in (0, 1, 2):
            for _ in range(3):
                tablero.soltar_ficha(c, AMARILLO)
            tablero.soltar_ficha(c, ROJO)
        for _ in range(3):
            tablero.soltar_ficha(3, ROJO)

        f = tablero.soltar_ficha(3, ROJO)
        self.assertEqual(f, 2)
        celdas = tablero.celdas_ganadoras(f, 3)
        esperadas = {(2, 0), (2, 1), (2, 2), (2, 3), (3, 3), (4, 3), (5, 3)}
        self.assertEqual(len(celdas), len(esperadas))
        self.assertEqual(set(celdas), esperadas)

    def test_empate_en_ficha_42(self) -> None:
        """Valida que llenar las 42 celdas sin 4 en linea termina en empate."""
        secuencia_empate = (
            [0, 2, 2, 0, 0, 2, 2, 0, 0, 2, 2, 0]
            + [1, 3, 3, 1, 1, 3, 3, 1, 1, 3, 3, 1]
            + [4, 6, 6, 4, 4, 6, 6, 4, 4, 6, 6, 4]
            + [5, 5, 5, 5, 5, 5]
        )
        self.assertEqual(len(secuencia_empate), FILAS * COLUMNAS)
        juego = Juego(turno_inicial=ROJO)
        for col in secuencia_empate:
            self.assertTrue(juego.jugar_columna(col))
        self.assertTrue(juego.tablero.esta_lleno())
        self.assertEqual(juego.estado, EstadoJuego.EMPATE)
        self.assertEqual(juego.puntajes, {ROJO: 0, AMARILLO: 0})

    def test_prioridad_victoria_sobre_empate_en_ficha_42(self) -> None:
        """Comprueba que una victoria en la ficha 42 prevalece sobre el empate."""
        secuencia_victoria_42 = (
            [0, 0, 0, 0, 0, 0]
            + [1, 1, 1, 1, 1, 1]
            + [4, 4, 4, 4, 4, 4]
            + [5, 5, 5, 5, 5]
            + [2, 2, 2, 2]
            + [3, 2]
            + [6, 3, 3, 3, 3]
            + [5, 3]
            + [6, 6, 6, 6, 6]
            + [2]
        )
        self.assertEqual(len(secuencia_victoria_42), FILAS * COLUMNAS)
        juego = Juego(turno_inicial=ROJO)
        for paso, col in enumerate(secuencia_victoria_42):
            self.assertEqual(juego.estado, EstadoJuego.JUGANDO, f"Terminó antes en paso {paso}")
            self.assertTrue(juego.jugar_columna(col))
        self.assertTrue(juego.tablero.esta_lleno())
        self.assertEqual(juego.estado, EstadoJuego.GANA_AMARILLO)
        self.assertEqual(juego.puntajes[AMARILLO], 1)

    def test_conservacion_de_marcador_al_reiniciar(self) -> None:
        """Verifica que reiniciar limpia el tablero pero conserva el marcador acumulado."""
        juego = Juego(turno_inicial=ROJO)
        for col in [0, 0, 1, 1, 2, 2, 3]:
            juego.jugar_columna(col)
        self.assertEqual(juego.estado, EstadoJuego.GANA_ROJO)
        self.assertEqual(juego.puntajes, {ROJO: 1, AMARILLO: 0})

        juego.reiniciar()
        self.assertEqual(juego.estado, EstadoJuego.JUGANDO)
        self.assertEqual(juego.puntajes, {ROJO: 1, AMARILLO: 0})
        self.assertEqual(juego.tablero.historial, [])
        self.assertIsNone(juego.ultima_jugada)
        self.assertEqual(juego.linea_ganadora, [])


# ------------------------------------------------------------- oponente IA y desacoplamiento
class TestOponenteIA(unittest.TestCase):
    """Verifica reglas de urgencia, integridad del tablero tras simular y desacoplamiento."""

    def test_urgencia_ganar_en_un_turno(self) -> None:
        """Comprueba que la IA toma una victoria inmediata en los tres niveles."""
        for dif in ("Fácil", "Media", "Difícil"):
            tablero = Tablero()
            for c in (0, 1, 2):
                tablero.soltar_ficha(c, AMARILLO)
            ia = OponenteIA(jugador=AMARILLO, dificultad=dif)
            self.assertEqual(ia.elegir_movimiento(tablero), 3)

    def test_urgencia_bloquear_derrota_en_un_turno(self) -> None:
        """Comprueba que la IA bloquea una derrota inmediata en los tres niveles."""
        for dif in ("Fácil", "Media", "Difícil"):
            tablero = Tablero()
            for c in (1, 2, 3):
                tablero.soltar_ficha(c, ROJO)
            tablero.soltar_ficha(0, AMARILLO)
            ia = OponenteIA(jugador=AMARILLO, dificultad=dif)
            self.assertEqual(ia.elegir_movimiento(tablero), 4)

    def test_ia_nunca_deja_tablero_modificado(self) -> None:
        """Garantiza que simular jugadas nunca deja efectos secundarios sobre el tablero."""
        tablero = Tablero()
        for col, jug in [(3, ROJO), (2, AMARILLO), (3, ROJO), (4, AMARILLO), (1, ROJO)]:
            tablero.soltar_ficha(col, jug)

        grid_antes = [fila[:] for fila in tablero.grid]
        alturas_antes = list(tablero.alturas)
        historial_antes = list(tablero.historial)

        for dif in ("Fácil", "Media", "Difícil"):
            ia = OponenteIA(jugador=AMARILLO, dificultad=dif)
            col = ia.elegir_movimiento(tablero)
            self.assertIn(col, tablero.movimientos_validos())
            self.assertEqual(tablero.grid, grid_antes)
            self.assertEqual(tablero.alturas, alturas_antes)
            self.assertEqual(tablero.historial, historial_antes)

    def test_desacoplamiento_sin_pygame_en_logica_e_ia(self) -> None:
        """Verifica que ninguno de los modulos de logica o IA importe pygame."""
        self.assertNotIn("pygame", sys.modules)


if __name__ == "__main__":
    unittest.main()
