# Team Number: Team 3
# Game Name: Connect Four
# Students: Julian David Campos Alvarado, Juan Camilo Mora Barrera, Ivan Andres Peñaloza Quintero

"""
ui_pygame.py - Interfaz grafica del juego (menu, pantalla de juego y animaciones).

Solo se encarga de dibujar y de leer las acciones del usuario (mouse y teclado).
Las reglas del juego viven en juego.py y la IA en ia_dyv.py; los valores
compartidos (tablero, jugadores y colores base) se importan de config.py.
"""

import sys
from typing import List, Optional, Tuple

import pygame

from config import (
    AMARILLO,
    COLOR_AZUL,
    COLOR_AZUL_OSCURO,
    COLOR_BLANCO,
    COLOR_FICHA,
    COLOR_FONDO,
    COLOR_GRIS,
    COLOR_HUECO,
    COLOR_TEXTO,
    COLUMNAS,
    FILAS,
    ROJO,
)
from juego import EstadoJuego, Juego


# ------------------------- ventana
ANCHO = 900
ALTO = 700
FPS = 60

# ------------------------- colores
# Los colores que ya existen en config.py se importan de alla (COLOR_FONDO,
# COLOR_AZUL, COLOR_BLANCO, COLOR_TEXTO, COLOR_HUECO, COLOR_FICHA, etc.).
# Aqui solo quedan los que son propios de esta interfaz.
COLOR_BARRA = COLOR_AZUL_OSCURO
COLOR_TARJETA = COLOR_BLANCO
COLOR_BORDE = (203, 213, 225)
COLOR_SOMBRA = (203, 213, 225)
COLOR_TEXTO_SUAVE = COLOR_GRIS

COLOR_AZUL_HOVER = (29, 78, 216)
COLOR_TABLERO = (30, 64, 175)
COLOR_TABLERO_BORDE = (23, 37, 84)

COLOR_ROJO = COLOR_FICHA[ROJO]
COLOR_ROJO_OSCURO = (153, 27, 27)
COLOR_ROJO_BRILLO = (248, 113, 113)

COLOR_AMARILLO = COLOR_FICHA[AMARILLO]
COLOR_AMARILLO_OSCURO = (161, 98, 7)
COLOR_AMARILLO_BRILLO = (253, 224, 71)

COLOR_ORO = (245, 158, 11)
COLOR_VERDE = (22, 163, 74)
COLOR_GRIS_BTN = (226, 232, 240)
COLOR_GRIS_BTN_HOVER = (203, 213, 225)
COLOR_PELIGRO = (220, 38, 38)
COLOR_PELIGRO_HOVER = (185, 28, 28)

# ------------------------- dificultades
# (texto que se muestra, valor que entiende OponenteIA en ia_dyv.py)
DIFICULTADES = [
    ("Easy", "facil"),
    ("Medium", "media"),
    ("Hard", "dificil"),
]

MAPA_DIFICULTAD_EN = {es: en for en, es in DIFICULTADES}
ORDEN_DIFICULTAD_ES = [es for _, es in DIFICULTADES]


class Interfaz:
    """Dibuja el menu y la partida, y traduce clics y teclas en jugadas."""

    def __init__(self, juego: Juego) -> None:
        pygame.init()
        pygame.display.set_caption("Connect Four - Team 3")
        self.pantalla = pygame.display.set_mode((ANCHO, ALTO))
        self.reloj = pygame.time.Clock()
        self.juego = juego

        self.pantalla_actual: str = "MENU"
        self.mostrar_instrucciones: bool = False
        self.ejecutando: bool = True
        self.columna_hover: Optional[int] = None
        self.esperando_ia_desde: Optional[int] = None
        self.retardo_ia_ms: int = 380

        # Fuentes del sistema
        self.fuente_titulo = pygame.font.SysFont("segoeui", 34, bold=True)
        self.fuente_subtitulo = pygame.font.SysFont("segoeui", 17)
        self.fuente_header_juego = pygame.font.SysFont("segoeui", 24, bold=True)
        self.fuente_seccion = pygame.font.SysFont("segoeui", 19, bold=True)
        self.fuente_boton = pygame.font.SysFont("segoeui", 17, bold=True)
        self.fuente_texto = pygame.font.SysFont("segoeui", 15)
        self.fuente_texto_bold = pygame.font.SysFont("segoeui", 15, bold=True)
        self.fuente_pequena = pygame.font.SysFont("segoeui", 13, bold=True)
        self.fuente_hud = pygame.font.SysFont("segoeui", 18, bold=True)

        # Geometría del tablero (COLUMNAS x FILAS, definidas en config.py)
        self.celda_tam = 62
        self.tablero_pad = 12
        self.tablero_ancho = COLUMNAS * self.celda_tam + 2 * self.tablero_pad
        self.tablero_alto = FILAS * self.celda_tam + 2 * self.tablero_pad
        self.tablero_x = (ANCHO - self.tablero_ancho) // 2
        self.tablero_y = 206
        self.radio_ficha = 24

        # Rectángulos de menú principal
        self.rect_btn_jugar = pygame.Rect(245, 182, 410, 56)
        self.rects_dificultad: List[Tuple[pygame.Rect, str, str]] = []
        seg_w = 410 // 3
        for i, (etiqueta, valor_es) in enumerate(DIFICULTADES):
            ancho_seg = seg_w if i < 2 else 410 - 2 * seg_w
            rect = pygame.Rect(245 + i * seg_w, 330, ancho_seg, 44)
            self.rects_dificultad.append((rect, etiqueta, valor_es))

        self.rect_primero_jugador = pygame.Rect(245, 424, 205, 44)
        self.rect_primero_ia = pygame.Rect(450, 424, 205, 44)
        self.rect_btn_instrucciones = pygame.Rect(245, 606, 190, 48)
        self.rect_btn_salir = pygame.Rect(465, 606, 190, 48)
        self.rect_modal = pygame.Rect(165, 105, 570, 485)
        self.rect_cerrar_modal = pygame.Rect(375, 530, 150, 42)

        # Rectángulos de botones inferiores en pantalla de juego
        self.rect_btn_nuevo = pygame.Rect(135, 646, 175, 40)
        self.rect_btn_dificultad = pygame.Rect(330, 646, 240, 40)
        self.rect_btn_menu = pygame.Rect(590, 646, 175, 40)

    # ------------------------- utilidades de geometria
    def _centro_celda(self, f: int, c: int) -> Tuple[int, int]:
        cx = self.tablero_x + self.tablero_pad + c * self.celda_tam + self.celda_tam // 2
        cy = self.tablero_y + self.tablero_pad + f * self.celda_tam + self.celda_tam // 2
        return (cx, cy)

    def _columna_desde_x(self, x: int) -> Optional[int]:
        inicio = self.tablero_x + self.tablero_pad
        fin = inicio + COLUMNAS * self.celda_tam
        if inicio <= x < fin:
            return (x - inicio) // self.celda_tam
        return None

    # ------------------------- dibujo de elementos basicos
    def _dibujar_ficha(
        self,
        cx: int,
        cy: int,
        radio: int,
        jugador: int,
        resaltada: bool = False,
    ) -> None:
        if jugador == ROJO:
            principal = COLOR_ROJO
            oscuro = COLOR_ROJO_OSCURO
            brillo = COLOR_ROJO_BRILLO
        else:
            principal = COLOR_AMARILLO
            oscuro = COLOR_AMARILLO_OSCURO
            brillo = COLOR_AMARILLO_BRILLO

        if resaltada:
            pygame.draw.circle(self.pantalla, COLOR_BLANCO, (cx, cy), radio + 5)
            pygame.draw.circle(self.pantalla, COLOR_ORO, (cx, cy), radio + 3)

        pygame.draw.circle(self.pantalla, oscuro, (cx, cy), radio)
        pygame.draw.circle(self.pantalla, principal, (cx, cy), radio - 3)
        pygame.draw.circle(
            self.pantalla, brillo, (cx - radio // 4, cy - radio // 4), max(4, radio // 5)
        )
        pygame.draw.circle(self.pantalla, oscuro, (cx, cy), radio - 6, 2)

    def _dibujar_trofeo(self, cx: int, cy: int) -> None:
        # Copa
        pygame.draw.rect(self.pantalla, COLOR_ORO, (cx - 10, cy - 12, 20, 14), border_radius=4)
        # Asas
        pygame.draw.arc(self.pantalla, COLOR_ORO, (cx - 16, cy - 10, 10, 10), 1.5, 4.7, 2)
        pygame.draw.arc(self.pantalla, COLOR_ORO, (cx + 6, cy - 10, 10, 10), -1.5, 1.6, 2)
        # Tallo y base
        pygame.draw.rect(self.pantalla, COLOR_ORO, (cx - 2, cy + 2, 4, 7))
        pygame.draw.rect(self.pantalla, COLOR_ORO, (cx - 9, cy + 8, 18, 4), border_radius=2)

    def _dibujar_texto_centrado(
        self,
        texto: str,
        fuente: pygame.font.Font,
        color: Tuple[int, int, int],
        centro: Tuple[int, int],
    ) -> None:
        superficie = fuente.render(texto, True, color)
        rect = superficie.get_rect(center=centro)
        self.pantalla.blit(superficie, rect)

    def _dibujar_texto_envuelto(
        self,
        texto: str,
        fuente: pygame.font.Font,
        color: Tuple[int, int, int],
        rect: pygame.Rect,
        espaciado: int = 5,
    ) -> None:
        palabras = texto.split(" ")
        lineas: List[str] = []
        linea_actual = ""

        for palabra in palabras:
            prueba = f"{linea_actual} {palabra}".strip()
            if fuente.size(prueba)[0] <= rect.width:
                linea_actual = prueba
            else:
                if linea_actual:
                    lineas.append(linea_actual)
                linea_actual = palabra
        if linea_actual:
            lineas.append(linea_actual)

        y = rect.top
        for linea in lineas:
            surf = fuente.render(linea, True, color)
            self.pantalla.blit(surf, (rect.left, y))
            y += surf.get_height() + espaciado

    def _dibujar_boton(
        self,
        rect: pygame.Rect,
        texto: str,
        color_base: Tuple[int, int, int],
        color_hover: Tuple[int, int, int],
        color_texto: Tuple[int, int, int],
        pos_mouse: Tuple[int, int],
        radio_borde: int = 10,
    ) -> None:
        hover = rect.collidepoint(pos_mouse)
        color = color_hover if hover else color_base
        pygame.draw.rect(self.pantalla, color, rect, border_radius=radio_borde)
        self._dibujar_texto_centrado(texto, self.fuente_boton, color_texto, rect.center)

    def _dibujar_tarjeta(self, rect: pygame.Rect, radio: int = 14) -> None:
        sombra = rect.move(0, 4)
        pygame.draw.rect(self.pantalla, COLOR_SOMBRA, sombra, border_radius=radio)
        pygame.draw.rect(self.pantalla, COLOR_TARJETA, rect, border_radius=radio)
        pygame.draw.rect(self.pantalla, COLOR_BORDE, rect, 1, border_radius=radio)

    # ------------------------- pantalla de menu
    def _dibujar_menu(self, pos_mouse: Tuple[int, int]) -> None:
        self.pantalla.fill(COLOR_FONDO)

        # Barra superior oscura
        pygame.draw.rect(self.pantalla, COLOR_BARRA, (0, 0, ANCHO, 108))
        self._dibujar_texto_centrado(
            "CONNECT FOUR", self.fuente_titulo, COLOR_BLANCO, (ANCHO // 2, 38)
        )
        self._dibujar_texto_centrado(
            "Divide and Conquer Strategy",
            self.fuente_subtitulo,
            (148, 163, 184),
            (ANCHO // 2, 78),
        )

        # Ilustraciones decorativas de fichas a los lados
        self._dibujar_ficha(86, 290, 42, ROJO)
        self._dibujar_ficha(110, 372, 32, AMARILLO)
        self._dibujar_ficha(814, 290, 42, AMARILLO)
        self._dibujar_ficha(790, 372, 32, ROJO)

        # Tarjeta central blanca
        tarjeta = pygame.Rect(185, 148, 530, 420)
        self._dibujar_tarjeta(tarjeta, radio=16)

        # Botón principal azul
        self._dibujar_boton(
            self.rect_btn_jugar,
            "Play Against the Computer",
            COLOR_AZUL,
            COLOR_AZUL_HOVER,
            COLOR_BLANCO,
            pos_mouse,
            radio_borde=12,
        )

        # Separador y sección Settings
        pygame.draw.line(self.pantalla, COLOR_BORDE, (225, 256), (675, 256), 1)
        self._dibujar_texto_centrado(
            "Settings", self.fuente_seccion, COLOR_TEXTO, (ANCHO // 2, 282)
        )

        # Selector segmentado Difficulty
        lbl_dif = self.fuente_texto_bold.render("Difficulty", True, COLOR_TEXTO_SUAVE)
        self.pantalla.blit(lbl_dif, (245, 304))

        contenedor_dif = pygame.Rect(245, 330, 410, 44)
        pygame.draw.rect(self.pantalla, COLOR_GRIS_BTN, contenedor_dif, border_radius=10)
        for rect, etiqueta, valor_es in self.rects_dificultad:
            seleccionado = self.juego.ia.dificultad == valor_es
            if seleccionado:
                pygame.draw.rect(self.pantalla, COLOR_AZUL, rect, border_radius=10)
                color_txt = COLOR_BLANCO
            else:
                if rect.collidepoint(pos_mouse):
                    pygame.draw.rect(
                        self.pantalla, COLOR_GRIS_BTN_HOVER, rect, border_radius=10
                    )
                color_txt = COLOR_TEXTO
            self._dibujar_texto_centrado(
                etiqueta, self.fuente_texto_bold, color_txt, rect.center
            )
        pygame.draw.rect(self.pantalla, COLOR_BORDE, contenedor_dif, 1, border_radius=10)

        # Selector segmentado First Move
        lbl_turno = self.fuente_texto_bold.render("First Move", True, COLOR_TEXTO_SUAVE)
        self.pantalla.blit(lbl_turno, (245, 398))

        contenedor_turno = pygame.Rect(245, 424, 410, 44)
        pygame.draw.rect(
            self.pantalla, COLOR_GRIS_BTN, contenedor_turno, border_radius=10
        )
        opciones_turno = [
            (self.rect_primero_jugador, "Player", ROJO),
            (self.rect_primero_ia, "Computer", AMARILLO),
        ]
        for rect, etiqueta, valor_turno in opciones_turno:
            seleccionado = self.juego.turno_inicial == valor_turno
            if seleccionado:
                pygame.draw.rect(self.pantalla, COLOR_AZUL, rect, border_radius=10)
                color_txt = COLOR_BLANCO
            else:
                if rect.collidepoint(pos_mouse):
                    pygame.draw.rect(
                        self.pantalla, COLOR_GRIS_BTN_HOVER, rect, border_radius=10
                    )
                color_txt = COLOR_TEXTO
            self._dibujar_texto_centrado(
                etiqueta, self.fuente_texto_bold, color_txt, rect.center
            )
        pygame.draw.rect(
            self.pantalla, COLOR_BORDE, contenedor_turno, 1, border_radius=10
        )

        # Indicador visual de fichas debajo de Settings
        self._dibujar_ficha(355, 518, 14, ROJO)
        txt_p = self.fuente_texto.render("Player (Red)", True, COLOR_TEXTO_SUAVE)
        self.pantalla.blit(txt_p, (377, 508))
        self._dibujar_ficha(500, 518, 14, AMARILLO)
        txt_c = self.fuente_texto.render("Computer (Yellow)", True, COLOR_TEXTO_SUAVE)
        self.pantalla.blit(txt_c, (522, 508))

        # Botones inferiores
        self._dibujar_boton(
            self.rect_btn_instrucciones,
            "Instructions",
            COLOR_GRIS_BTN,
            COLOR_GRIS_BTN_HOVER,
            COLOR_TEXTO,
            pos_mouse,
        )
        self._dibujar_boton(
            self.rect_btn_salir,
            "Exit",
            COLOR_PELIGRO,
            COLOR_PELIGRO_HOVER,
            COLOR_BLANCO,
            pos_mouse,
        )

        if self.mostrar_instrucciones:
            self._dibujar_modal_instrucciones(pos_mouse)

    def _dibujar_modal_instrucciones(self, pos_mouse: Tuple[int, int]) -> None:
        overlay = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
        overlay.fill((15, 23, 42, 150))
        self.pantalla.blit(overlay, (0, 0))

        self._dibujar_tarjeta(self.rect_modal, radio=16)
        self._dibujar_texto_centrado(
            "Instructions",
            self.fuente_header_juego,
            COLOR_TEXTO,
            (self.rect_modal.centerx, self.rect_modal.top + 38),
        )
        pygame.draw.line(
            self.pantalla,
            COLOR_BORDE,
            (self.rect_modal.left + 30, self.rect_modal.top + 66),
            (self.rect_modal.right - 30, self.rect_modal.top + 66),
            1,
        )

        reglas = [
            "1. Connect four of your discs in a row horizontally, vertically, or diagonally to win.",
            "2. Click any column on the board or press keys 1 to 7 to drop a disc.",
            "3. Discs fall to the lowest available space in the chosen column.",
            "4. Difficulty levels:",
            "   - Easy: Divide and Conquer heuristic with occasional random moves.",
            "   - Medium: Full Divide and Conquer evaluation and move selection.",
            "   - Hard: Depth-4 Negamax with alpha-beta pruning.",
            "5. If all 42 spaces fill with no 4-in-a-row, the game ends in a draw.",
        ]

        y = self.rect_modal.top + 82
        for regla in reglas:
            area = pygame.Rect(
                self.rect_modal.left + 34, y, self.rect_modal.width - 68, 48
            )
            self._dibujar_texto_envuelto(regla, self.fuente_texto, COLOR_TEXTO, area, 2)
            # Calcular avance real de altura
            palabras = regla.split(" ")
            lineas = 1
            actual = ""
            for p in palabras:
                prueba = f"{actual} {p}".strip()
                if self.fuente_texto.size(prueba)[0] <= area.width:
                    actual = prueba
                else:
                    lineas += 1
                    actual = p
            y += lineas * (self.fuente_texto.get_height() + 2) + 5

        self._dibujar_boton(
            self.rect_cerrar_modal,
            "Close",
            COLOR_AZUL,
            COLOR_AZUL_HOVER,
            COLOR_BLANCO,
            pos_mouse,
        )

    # ------------------------- pantalla de juego
    def _mensaje_estado_ui(self) -> str:
        # "Column full" es el texto exacto que debe producir juego.py en
        # juego.mensaje cuando se intenta jugar en una columna llena.
        if self.juego.mensaje == "Column full":
            return "Column full!"
        if self.juego.estado == EstadoJuego.GANA_ROJO:
            return "CONGRATULATIONS! You have won the game!"
        if self.juego.estado == EstadoJuego.GANA_AMARILLO:
            return "Computer wins!"
        if self.juego.estado == EstadoJuego.EMPATE:
            return "It's a draw!"
        if self.juego.turno == ROJO:
            return "Your turn"
        return "Computer thinking..."

    def _dibujar_pantalla_juego(
        self,
        pos_mouse: Tuple[int, int],
        celda_oculta: Optional[Tuple[int, int]] = None,
        ficha_animada: Optional[Tuple[int, float, int]] = None,
    ) -> None:
        self.pantalla.fill(COLOR_FONDO)

        # Barra superior oscura
        pygame.draw.rect(self.pantalla, COLOR_BARRA, (0, 0, ANCHO, 56))
        self._dibujar_texto_centrado(
            "Connect Four", self.fuente_header_juego, COLOR_BLANCO, (ANCHO // 2, 28)
        )

        # HUD superior: 3 tarjetas
        tarjeta_izq = pygame.Rect(24, 68, 220, 72)
        tarjeta_cen = pygame.Rect(264, 68, 372, 72)
        tarjeta_der = pygame.Rect(656, 68, 220, 72)

        self._dibujar_tarjeta(tarjeta_izq, radio=12)
        self._dibujar_tarjeta(tarjeta_cen, radio=12)
        self._dibujar_tarjeta(tarjeta_der, radio=12)

        # Tarjeta izquierda: PLAYER
        self._dibujar_ficha(60, 104, 18, ROJO)
        self.pantalla.blit(
            self.fuente_texto_bold.render("PLAYER", True, COLOR_TEXTO), (92, 82)
        )
        self.pantalla.blit(
            self.fuente_texto.render(
                f"Wins: {self.juego.puntajes[ROJO]}", True, COLOR_TEXTO_SUAVE
            ),
            (92, 106),
        )

        # Tarjeta central: turno o fin de partida
        if self.juego.estado == EstadoJuego.JUGANDO:
            if self.juego.turno == ROJO:
                self._dibujar_ficha(tarjeta_cen.left + 44, 104, 14, ROJO)
                self._dibujar_texto_centrado(
                    "YOUR TURN",
                    self.fuente_hud,
                    COLOR_ROJO,
                    (tarjeta_cen.centerx + 12, 104),
                )
            else:
                self._dibujar_ficha(tarjeta_cen.left + 38, 104, 14, AMARILLO)
                self._dibujar_texto_centrado(
                    "COMPUTER'S TURN",
                    self.fuente_hud,
                    COLOR_AMARILLO_OSCURO,
                    (tarjeta_cen.centerx + 14, 104),
                )
        elif self.juego.estado in (EstadoJuego.GANA_ROJO, EstadoJuego.GANA_AMARILLO):
            self._dibujar_trofeo(tarjeta_cen.left + 40, 104)
            color_vic = (
                COLOR_VERDE
                if self.juego.estado == EstadoJuego.GANA_ROJO
                else COLOR_AMARILLO_OSCURO
            )
            self._dibujar_texto_centrado(
                "VICTORY! 4 IN A ROW!",
                self.fuente_hud,
                color_vic,
                (tarjeta_cen.centerx + 14, 104),
            )
        else:
            self._dibujar_texto_centrado(
                "DRAW!", self.fuente_hud, COLOR_TEXTO, tarjeta_cen.center
            )

        # Tarjeta derecha: COMPUTER
        self._dibujar_ficha(692, 104, 18, AMARILLO)
        self.pantalla.blit(
            self.fuente_texto_bold.render("COMPUTER", True, COLOR_TEXTO), (724, 82)
        )
        self.pantalla.blit(
            self.fuente_texto.render(
                f"Wins: {self.juego.puntajes[AMARILLO]}", True, COLOR_TEXTO_SUAVE
            ),
            (724, 106),
        )

        # Panel izquierdo: LAST MOVE
        panel_izq = pygame.Rect(24, 206, 176, 210)
        self._dibujar_tarjeta(panel_izq, radio=12)
        self._dibujar_texto_centrado(
            "LAST MOVE",
            self.fuente_pequena,
            COLOR_TEXTO_SUAVE,
            (panel_izq.centerx, panel_izq.top + 24),
        )
        pygame.draw.line(
            self.pantalla,
            COLOR_BORDE,
            (panel_izq.left + 16, panel_izq.top + 42),
            (panel_izq.right - 16, panel_izq.top + 42),
            1,
        )
        if self.juego.ultima_jugada is not None:
            uf, uc = self.juego.ultima_jugada
            color_ultima = self.juego.tablero.grid[uf][uc]
            if color_ultima in (ROJO, AMARILLO):
                self._dibujar_ficha(panel_izq.centerx, panel_izq.top + 96, 24, color_ultima)
                nombre_color = "Player" if color_ultima == ROJO else "Computer"
                self._dibujar_texto_centrado(
                    nombre_color,
                    self.fuente_texto,
                    COLOR_TEXTO_SUAVE,
                    (panel_izq.centerx, panel_izq.top + 140),
                )
                self._dibujar_texto_centrado(
                    f"Column: {uc + 1}",
                    self.fuente_texto_bold,
                    COLOR_TEXTO,
                    (panel_izq.centerx, panel_izq.top + 172),
                )
        else:
            self._dibujar_texto_centrado(
                "No moves yet",
                self.fuente_texto,
                COLOR_TEXTO_SUAVE,
                (panel_izq.centerx, panel_izq.top + 115),
            )
            self._dibujar_texto_centrado(
                "Column: -",
                self.fuente_texto_bold,
                COLOR_TEXTO_SUAVE,
                (panel_izq.centerx, panel_izq.top + 152),
            )

        # Panel derecho: MESSAGES
        panel_der = pygame.Rect(700, 206, 176, 210)
        self._dibujar_tarjeta(panel_der, radio=12)
        self._dibujar_texto_centrado(
            "MESSAGES",
            self.fuente_pequena,
            COLOR_TEXTO_SUAVE,
            (panel_der.centerx, panel_der.top + 24),
        )
        pygame.draw.line(
            self.pantalla,
            COLOR_BORDE,
            (panel_der.left + 16, panel_der.top + 42),
            (panel_der.right - 16, panel_der.top + 42),
            1,
        )
        msg_texto = self._mensaje_estado_ui()
        color_msg = COLOR_TEXTO
        if msg_texto == "Column full!":
            color_msg = COLOR_ROJO
        elif self.juego.estado == EstadoJuego.GANA_ROJO:
            color_msg = COLOR_VERDE
        elif self.juego.estado == EstadoJuego.GANA_AMARILLO:
            color_msg = COLOR_AMARILLO_OSCURO
        area_msg = pygame.Rect(panel_der.left + 16, panel_der.top + 58, 144, 136)
        self._dibujar_texto_envuelto(msg_texto, self.fuente_texto_bold, color_msg, area_msg, 6)

        # Previsualización de ficha flotante sobre la columna del mouse
        if (
            ficha_animada is None
            and self.juego.estado == EstadoJuego.JUGANDO
            and self.juego.turno == ROJO
            and self.columna_hover is not None
        ):
            cx_prev, _ = self._centro_celda(0, self.columna_hover)
            self._dibujar_ficha(cx_prev, 176, self.radio_ficha, ROJO)

        # Tablero central (marco azul + huecos + fichas)
        rect_tablero = pygame.Rect(
            self.tablero_x, self.tablero_y, self.tablero_ancho, self.tablero_alto
        )
        pygame.draw.rect(
            self.pantalla, COLOR_SOMBRA, rect_tablero.move(0, 6), border_radius=16
        )
        pygame.draw.rect(
            self.pantalla, COLOR_TABLERO, rect_tablero, border_radius=16
        )
        pygame.draw.rect(
            self.pantalla, COLOR_TABLERO_BORDE, rect_tablero, 3, border_radius=16
        )

        # Dibujar huecos del tablero
        for f in range(FILAS):
            for c in range(COLUMNAS):
                cx, cy = self._centro_celda(f, c)
                pygame.draw.circle(self.pantalla, COLOR_HUECO, (cx, cy), self.radio_ficha)

        # Si hay ficha cayendo, dibujarla en su posición actual antes de las fijas
        if ficha_animada is not None:
            col_a, y_a, jug_a = ficha_animada
            cx_a, _ = self._centro_celda(0, col_a)
            self._dibujar_ficha(cx_a, int(y_a), self.radio_ficha, jug_a)

        # Dibujar fichas colocadas
        ganadoras = set(self.juego.linea_ganadora)
        grid = self.juego.tablero.grid
        for f in range(FILAS):
            for c in range(COLUMNAS):
                if celda_oculta is not None and (f, c) == celda_oculta:
                    continue
                val = grid[f][c]
                if val in (ROJO, AMARILLO):
                    cx, cy = self._centro_celda(f, c)
                    resaltada = (f, c) in ganadoras and ficha_animada is None
                    self._dibujar_ficha(cx, cy, self.radio_ficha, val, resaltada=resaltada)

        # Círculos numerados 1..7 debajo de las columnas
        for c in range(COLUMNAS):
            cx, _ = self._centro_celda(0, c)
            cy_num = self.tablero_y + self.tablero_alto + 20
            hover_col = (
                self.columna_hover == c
                and self.juego.estado == EstadoJuego.JUGANDO
                and self.juego.turno == ROJO
            )
            bg_num = COLOR_AZUL if hover_col else COLOR_GRIS_BTN
            fg_num = COLOR_BLANCO if hover_col else COLOR_TEXTO
            pygame.draw.circle(self.pantalla, bg_num, (cx, cy_num), 13)
            self._dibujar_texto_centrado(
                str(c + 1), self.fuente_pequena, fg_num, (cx, cy_num)
            )

        # Barra inferior de botones
        self._dibujar_boton(
            self.rect_btn_nuevo,
            "New game",
            COLOR_AZUL,
            COLOR_AZUL_HOVER,
            COLOR_BLANCO,
            pos_mouse,
        )
        dif_en = MAPA_DIFICULTAD_EN.get(self.juego.ia.dificultad, "Medium")
        self._dibujar_boton(
            self.rect_btn_dificultad,
            f"Difficulty: {dif_en}",
            COLOR_GRIS_BTN,
            COLOR_GRIS_BTN_HOVER,
            COLOR_TEXTO,
            pos_mouse,
        )
        self._dibujar_boton(
            self.rect_btn_menu,
            "Main menu",
            COLOR_GRIS_BTN,
            COLOR_GRIS_BTN_HOVER,
            COLOR_TEXTO,
            pos_mouse,
        )

    # ------------------------- animacion
    def animar_caida(self, col: int, fila_destino: int, jugador: int) -> None:
        _, y_destino = self._centro_celda(fila_destino, col)
        y_actual = 176.0
        velocidad = 0.0
        gravedad = 2.6

        while y_actual < y_destino and self.ejecutando:
            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    self.ejecutando = False
                    return

            velocidad += gravedad
            y_actual += velocidad
            if y_actual > y_destino:
                y_actual = float(y_destino)

            self._dibujar_pantalla_juego(
                pygame.mouse.get_pos(),
                celda_oculta=(fila_destino, col),
                ficha_animada=(col, y_actual, jugador),
            )
            pygame.display.flip()
            self.reloj.tick(FPS)

    # ------------------------- acciones del usuario
    def _ciclar_dificultad(self) -> None:
        actual = self.juego.ia.dificultad
        if actual in ORDEN_DIFICULTAD_ES:
            idx = (ORDEN_DIFICULTAD_ES.index(actual) + 1) % len(ORDEN_DIFICULTAD_ES)
        else:
            idx = 1
        self.juego.ia.dificultad = ORDEN_DIFICULTAD_ES[idx]

    def _intentar_jugada_humana(self, col: int) -> None:
        if self.juego.estado != EstadoJuego.JUGANDO or self.juego.turno != ROJO:
            return
        jugador = self.juego.turno
        if self.juego.jugar_columna(col):
            if self.juego.ultima_jugada is not None:
                f, c = self.juego.ultima_jugada
                self.animar_caida(c, f, jugador)
            if self.juego.estado == EstadoJuego.JUGANDO and self.juego.turno == AMARILLO:
                self.esperando_ia_desde = pygame.time.get_ticks()

    def _manejar_clic_menu(self, pos: Tuple[int, int]) -> None:
        if self.mostrar_instrucciones:
            if self.rect_cerrar_modal.collidepoint(pos) or not self.rect_modal.collidepoint(
                pos
            ):
                self.mostrar_instrucciones = False
            return

        if self.rect_btn_jugar.collidepoint(pos):
            self.juego.iniciar_partida(self.juego.turno_inicial)
            self.pantalla_actual = "JUEGO"
            self.columna_hover = None
            if self.juego.turno == AMARILLO:
                self.esperando_ia_desde = pygame.time.get_ticks()
            else:
                self.esperando_ia_desde = None
            return

        for rect, _, valor_es in self.rects_dificultad:
            if rect.collidepoint(pos):
                self.juego.ia.dificultad = valor_es
                return

        if self.rect_primero_jugador.collidepoint(pos):
            self.juego.turno_inicial = ROJO
            return

        if self.rect_primero_ia.collidepoint(pos):
            self.juego.turno_inicial = AMARILLO
            return

        if self.rect_btn_instrucciones.collidepoint(pos):
            self.mostrar_instrucciones = True
            return

        if self.rect_btn_salir.collidepoint(pos):
            self.ejecutando = False

    def _manejar_clic_juego(self, pos: Tuple[int, int]) -> None:
        if self.rect_btn_nuevo.collidepoint(pos):
            self.juego.reiniciar()
            if self.juego.turno == AMARILLO:
                self.esperando_ia_desde = pygame.time.get_ticks()
            else:
                self.esperando_ia_desde = None
            return

        if self.rect_btn_dificultad.collidepoint(pos):
            self._ciclar_dificultad()
            return

        if self.rect_btn_menu.collidepoint(pos):
            self.pantalla_actual = "MENU"
            self.esperando_ia_desde = None
            return

        if self.juego.estado == EstadoJuego.JUGANDO and self.juego.turno == ROJO:
            area_clic_tablero = pygame.Rect(
                self.tablero_x,
                150,
                self.tablero_ancho,
                self.tablero_alto + 90,
            )
            if area_clic_tablero.collidepoint(pos):
                col = self._columna_desde_x(pos[0])
                if col is not None:
                    self._intentar_jugada_humana(col)

    # ------------------------- turno de la IA
    def _actualizar_turno_ia(self) -> None:
        if (
            self.pantalla_actual != "JUEGO"
            or self.juego.estado != EstadoJuego.JUGANDO
            or self.juego.turno != AMARILLO
        ):
            self.esperando_ia_desde = None
            return

        ahora = pygame.time.get_ticks()
        if self.esperando_ia_desde is None:
            self.esperando_ia_desde = ahora
            return

        if ahora - self.esperando_ia_desde >= self.retardo_ia_ms:
            self.esperando_ia_desde = None
            col = self.juego.turno_ia()
            if col is not None and self.juego.ultima_jugada is not None:
                f, c = self.juego.ultima_jugada
                self.animar_caida(c, f, AMARILLO)

    # ------------------------- bucle principal
    def bucle_principal(self) -> None:
        teclas_columna = {
            pygame.K_1: 0,
            pygame.K_2: 1,
            pygame.K_3: 2,
            pygame.K_4: 3,
            pygame.K_5: 4,
            pygame.K_6: 5,
            pygame.K_7: 6,
            pygame.K_KP1: 0,
            pygame.K_KP2: 1,
            pygame.K_KP3: 2,
            pygame.K_KP4: 3,
            pygame.K_KP5: 4,
            pygame.K_KP6: 5,
            pygame.K_KP7: 6,
        }

        while self.ejecutando:
            pos_mouse = pygame.mouse.get_pos()

            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    self.ejecutando = False
                elif evento.type == pygame.MOUSEMOTION:
                    if self.pantalla_actual == "JUEGO":
                        self.columna_hover = self._columna_desde_x(evento.pos[0])
                elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                    if self.pantalla_actual == "MENU":
                        self._manejar_clic_menu(evento.pos)
                    else:
                        self._manejar_clic_juego(evento.pos)
                elif evento.type == pygame.KEYDOWN:
                    if self.pantalla_actual == "MENU" and self.mostrar_instrucciones:
                        if evento.key == pygame.K_ESCAPE:
                            self.mostrar_instrucciones = False
                    elif self.pantalla_actual == "JUEGO":
                        if evento.key in teclas_columna:
                            self._intentar_jugada_humana(teclas_columna[evento.key])

            if self.pantalla_actual == "MENU":
                self._dibujar_menu(pos_mouse)
                pygame.display.flip()
            else:
                self._dibujar_pantalla_juego(pos_mouse)
                pygame.display.flip()
                self._actualizar_turno_ia()

            self.reloj.tick(FPS)

        pygame.quit()
        sys.exit(0)