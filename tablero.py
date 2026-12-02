# Team Number: Team 3
# Game Name: Connect Four
# Students: Julian David Campos Alvarado, Juan Camilo Mora Barrera, Ivan Andres Peñaloza Quintero

"""
tablero.py - Modelo del tablero de Connect Four y verificacion de victorias.

Este archivo encapsula la representacion interna de la cuadricula 6x7, la
fisica de gravedad en tiempo constante O(1), el historial de jugadas para
deshacer movimientos y la deteccion de cuatro o mas fichas en linea,
manteniendo separada la estructura de datos de la interfaz grafica y la IA.
"""

from typing import List, Tuple

from config import COLUMNAS, DIRECCIONES, FILAS, VACIO


class Tablero:
    """Representa el tablero de Connect Four y sus reglas fisicas y de victoria."""

    # ------------------------------------------------------------- estado inicial
    def __init__(self) -> None:
        """Inicializa un tablero vacio de 6 filas por 7 columnas."""
        # Matriz 6x7: la fila 0 es la parte superior y la fila 5 es el fondo.
        self.grid: List[List[int]] = [
            [VACIO for _ in range(COLUMNAS)] for _ in range(FILAS)
        ]

        # Cantidad de fichas apiladas en cada columna (permite calcular gravedad en O(1)).
        self.alturas: List[int] = [0] * COLUMNAS

        # Pila de jugadas realizadas como tuplas (fila, columna) para deshacer en O(1).
        self.historial: List[Tuple[int, int]] = []

    # ------------------------------------------------------------- jugadas y gravedad
    def columna_valida(self, c: int) -> bool:
        """Indica si la columna esta dentro de rango y aun tiene espacio libre."""
        return 0 <= c < COLUMNAS and self.alturas[c] < FILAS

    def soltar_ficha(self, c: int, jugador: int) -> int:
        """Coloca una ficha aplicando gravedad en O(1) y devuelve la fila destino, o -1 si es invalida."""
        if not self.columna_valida(c):
            return -1

        # La fila destino se calcula directamente con la altura actual sin recorrer la columna.
        f = FILAS - 1 - self.alturas[c]
        self.grid[f][c] = jugador
        self.alturas[c] += 1
        self.historial.append((f, c))
        return f

    def deshacer(self) -> None:
        """Revierte la ultima ficha colocada en O(1) usando la pila de historial."""
        if not self.historial:
            return

        # Desapila la ultima coordenada y restaura tanto la celda como la altura.
        f, c = self.historial.pop()
        self.grid[f][c] = VACIO
        self.alturas[c] -= 1

    def movimientos_validos(self) -> List[int]:
        """Devuelve la lista de indices de columnas que aun admiten fichas."""
        return [c for c in range(COLUMNAS) if self.alturas[c] < FILAS]

    def esta_lleno(self) -> bool:
        """Indica si las 42 celdas del tablero estan ocupadas."""
        return len(self.historial) == FILAS * COLUMNAS

    # ------------------------------------------------------------- deteccion de victoria
    def contar(self, f: int, c: int, df: int, dc: int, jugador: int) -> int:
        """Cuenta fichas consecutivas iguales a `jugador` avanzando desde `(f + df, c + dc)`."""
        cuenta = 0
        nf = f + df
        nc = c + dc
        while 0 <= nf < FILAS and 0 <= nc < COLUMNAS and self.grid[nf][nc] == jugador:
            cuenta += 1
            nf += df
            nc += dc
        return cuenta

    def hay_cuatro_en_linea(self, f: int, c: int) -> bool:
        """Verifica en O(1) si la ficha en `(f, c)` forma cuatro o mas fichas en linea."""
        jugador = self.grid[f][c]
        if jugador == VACIO:
            return False

        # Revisa las 4 direcciones sumando la celda actual y ambos sentidos de cada eje.
        for df, dc in DIRECCIONES:
            total = (
                1
                + self.contar(f, c, df, dc, jugador)
                + self.contar(f, c, -df, -dc, jugador)
            )
            if total >= 4:
                return True
        return False

    def celdas_ganadoras(self, f: int, c: int) -> List[Tuple[int, int]]:
        """Devuelve sin duplicados todas las celdas de lineas ganadoras que pasan por `(f, c)`."""
        jugador = self.grid[f][c]
        if jugador == VACIO:
            return []

        ganadoras: List[Tuple[int, int]] = []
        # Conjunto auxiliar para evitar duplicar la interseccion en victorias dobles.
        vistas = set()

        for df, dc in DIRECCIONES:
            linea: List[Tuple[int, int]] = [(f, c)]

            # Avanza en sentido positivo (+df, +dc).
            nf, nc = f + df, c + dc
            while (
                0 <= nf < FILAS
                and 0 <= nc < COLUMNAS
                and self.grid[nf][nc] == jugador
            ):
                linea.append((nf, nc))
                nf += df
                nc += dc

            # Avanza en sentido negativo (-df, -dc).
            nf, nc = f - df, c - dc
            while (
                0 <= nf < FILAS
                and 0 <= nc < COLUMNAS
                and self.grid[nf][nc] == jugador
            ):
                linea.append((nf, nc))
                nf -= df
                nc -= dc

            # Incluye lineas de 4, lineas extendidas (5, 6 o 7) y cruces simultaneos.
            if len(linea) >= 4:
                for celda in linea:
                    if celda not in vistas:
                        vistas.add(celda)
                        ganadoras.append(celda)

        return ganadoras

    def puede_ganar(self, c: int, jugador: int) -> bool:
        """Simula soltar una ficha en `c` y verifica si `jugador` gana de inmediato."""
        f = self.soltar_ficha(c, jugador)
        if f == -1:
            return False
        gana = self.hay_cuatro_en_linea(f, c)
        self.deshacer()
        return gana
