"""
Tela de instruções do jogo.
"""

import pygame

from src.settings import (
    WINDOW_WIDTH,
    WINDOW_HEIGHT,
    FPS,
    COLOR_BACKGROUND,
    COLOR_WHITE,
    COLOR_GRAY,
    COLOR_ACCENT_BLUE,
    APP_VERSION,
    GAME_MODE_LABEL,
)
from src.ui.components.button import Button
from src.ui.components.text_toggle import TextToggle
from src.resources.fonts import get_font

HOW_TO_PLAY_TITLE = "HOW TO PLAY"
HOW_TO_PLAY_LABEL_BACK = "BACK"

HOW_TO_PLAY_OBJECTIVE_TITLE = "OBJECTIVE"
HOW_TO_PLAY_OBJECTIVE_LINES = [
    "Fit the falling pieces together to complete lines.",
    "Clear multiple lines at once to send garbage to your opponent.",
    "The last player standing wins.",
]

HOW_TO_PLAY_CONTROLS_TITLE = "CONTROLS"
HOW_TO_PLAY_CONTROLS = [
    ("A / LEFT ARROW", "Move left"),
    ("D / RIGHT ARROW", "Move right"),
    ("W / UP ARROW", "Rotate piece"),
    ("S / DOWN ARROW", "Soft drop"),
    ("SPACE", "Hard drop"),
    ("ESC", "Quit"),
]

HOW_TO_PLAY_ATTACK_TITLE = "ATTACK"
HOW_TO_PLAY_ATTACK_LINES = [
    "Garbage lines are gray, with one",
    "random gap, and rise from the bottom",
    "of your opponent's board.",
]
HOW_TO_PLAY_ATTACK_TABLE = [
    ("Double (2 lines)", "1 garbage line"),
    ("Triple (3 lines)", "2 garbage lines"),
    ("Tetris (4 lines)", "4 garbage lines"),
]


class HowToPlay:
    """
    Renderiza e controla a tela de instruções do jogo.
    """

    def __init__(self, screen: pygame.Surface, music_toggle: TextToggle) -> None:
        """
        Inicializa a tela de instruções e seus elementos visuais.
        """
        self.screen = screen
        self.music_toggle = music_toggle
        self.running = True

        self.font_title = get_font(32)
        self.font_section = get_font(14)
        self.font_text = get_font(9)
        self.font_button = get_font(11)
        self.font_footer = get_font(8)

        self.back_button = self._create_back_button()
        self.back_button.selected = True

    def _create_back_button(self) -> Button:
        """
        Cria e configura o botão de voltar ao menu principal.
        """
        button_width = 340
        button_height = 48

        rect = pygame.Rect(
            (WINDOW_WIDTH - button_width) // 2,
            WINDOW_HEIGHT - 118,
            button_width,
            button_height,
        )

        return Button(
            rect,
            HOW_TO_PLAY_LABEL_BACK,
            self.font_button,
            self.on_back,
        )

    def on_back(self) -> None:
        """
        Encerra a tela de instruções e retorna ao menu principal.
        """
        self.running = False

    def _handle_key(self, event: pygame.event.Event) -> None:
        """
        Processa a navegação via teclado.
        """
        if event.key in (
            pygame.K_ESCAPE,
            pygame.K_RETURN,
            pygame.K_KP_ENTER,
            pygame.K_SPACE,
        ):
            self.back_button.activate()

    def run(self) -> None:
        """
        Executa o loop principal da tela de instruções e processa os eventos.
        """
        clock = pygame.time.Clock()

        while self.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.event.post(pygame.event.Event(pygame.QUIT))
                    self.running = False

                elif event.type == pygame.KEYDOWN:
                    self._handle_key(event)

                self.music_toggle.handle_event(event)
                self.back_button.handle_event(event)

                if not self.running:
                    break

            if not self.running:
                break

            mouse_position = pygame.mouse.get_pos()
            self.back_button.update_hover(mouse_position)

            self.draw()

            pygame.display.flip()
            clock.tick(FPS)

    def draw(self) -> None:
        """
        Renderiza todos os elementos da tela na janela.
        """
        self.screen.fill(COLOR_BACKGROUND)

        self._draw_header()
        self._draw_objective()
        self._draw_controls()
        self._draw_attack()

        self.back_button.draw(self.screen)
        self.music_toggle.draw(self.screen)

        self._draw_footer()

    def _draw_header(self) -> None:
        """
        Renderiza o título da tela.
        """
        center_x = WINDOW_WIDTH // 2

        title_surface = self.font_title.render(
            HOW_TO_PLAY_TITLE,
            True,
            COLOR_WHITE,
        )
        title_rect = title_surface.get_rect(
            center=(center_x, 98),
        )

        self.screen.blit(title_surface, title_rect)

    def _draw_section_title(self, text: str, center_x: int, y: int) -> None:
        """
        Renderiza o título de uma seção.
        """
        surface = self.font_section.render(
            text,
            True,
            COLOR_ACCENT_BLUE,
        )
        rect = surface.get_rect(
            center=(center_x, y),
        )

        self.screen.blit(surface, rect)

    def _draw_text_lines(
        self,
        lines: list[str],
        center_x: int,
        y: int,
        line_gap: int,
    ) -> None:
        """
        Renderiza linhas de texto.
        """
        for index, line in enumerate(lines):
            surface = self.font_text.render(
                line,
                True,
                COLOR_WHITE,
            )
            rect = surface.get_rect(
                center=(
                    center_x,
                    y + index * line_gap,
                ),
            )

            self.screen.blit(surface, rect)

    def _two_columns_size(self, rows: list[tuple[str, str]]) -> tuple[int, int]:
        """
        Calcula a largura das colunas esquerda e direita de uma tabela.
        """
        left_width = max(self.font_text.size(left)[0] for left, _ in rows)
        right_width = max(self.font_text.size(right)[0] for _, right in rows)

        return left_width, right_width

    def _controls_width(self) -> int:
        """
        Calcula a largura total da seção de controles.
        """
        column_gap = 40

        left_width, right_width = self._two_columns_size(HOW_TO_PLAY_CONTROLS)
        table_width = left_width + column_gap + right_width
        title_width = self.font_section.size(HOW_TO_PLAY_CONTROLS_TITLE)[0]

        return max(table_width, title_width)

    def _attack_width(self) -> int:
        """
        Calcula a largura total da seção de ataque.
        """
        column_gap = 40

        left_width, right_width = self._two_columns_size(HOW_TO_PLAY_ATTACK_TABLE)
        table_width = left_width + column_gap + right_width
        title_width = self.font_section.size(HOW_TO_PLAY_ATTACK_TITLE)[0]
        lines_width = max(
            self.font_text.size(line)[0] for line in HOW_TO_PLAY_ATTACK_LINES
        )

        return max(table_width, title_width, lines_width)

    def _get_controls_and_attack_centers_x(self) -> tuple[int, int]:
        """
        Calcula o centro horizontal das seções CONTROLS e ATTACK,
        centralizando o conjunto na janela.
        """
        sections_gap = 80

        controls_width = self._controls_width()
        attack_width = self._attack_width()

        total_width = controls_width + sections_gap + attack_width
        start_x = (WINDOW_WIDTH - total_width) // 2

        controls_center_x = start_x + controls_width // 2
        attack_center_x = start_x + controls_width + sections_gap + attack_width // 2

        return controls_center_x, attack_center_x

    def _draw_two_columns(
        self,
        rows: list[tuple[str, str]],
        center_x: int,
        y: int,
        row_gap: int,
    ) -> None:
        """
        Renderiza pares de textos em duas colunas, com o bloco centralizado.
        """
        column_gap = 40

        left_width, right_width = self._two_columns_size(rows)
        total_width = left_width + column_gap + right_width

        start_x = center_x - total_width // 2
        left_right_x = start_x + left_width
        right_left_x = left_right_x + column_gap

        for index, (left_label, right_label) in enumerate(rows):
            row_y = y + index * row_gap

            left_surface = self.font_text.render(
                left_label,
                True,
                COLOR_WHITE,
            )
            left_rect = left_surface.get_rect(
                midright=(left_right_x, row_y),
            )

            right_surface = self.font_text.render(
                right_label,
                True,
                COLOR_GRAY,
            )
            right_rect = right_surface.get_rect(
                midleft=(right_left_x, row_y),
            )

            self.screen.blit(left_surface, left_rect)
            self.screen.blit(right_surface, right_rect)

    def _draw_objective(self) -> None:
        """
        Renderiza a seção com o objetivo do jogo.
        """
        center_x = WINDOW_WIDTH // 2

        title_y = 164
        text_y = 190
        line_gap = 18

        self._draw_section_title(
            HOW_TO_PLAY_OBJECTIVE_TITLE,
            center_x,
            title_y,
        )
        self._draw_text_lines(
            HOW_TO_PLAY_OBJECTIVE_LINES,
            center_x,
            text_y,
            line_gap,
        )

    def _draw_controls(self) -> None:
        """
        Renderiza a seção de controles na coluna da esquerda.
        """
        center_x, _ = self._get_controls_and_attack_centers_x()

        title_y = 283
        content_y = 309
        line_gap = 18

        self._draw_section_title(
            HOW_TO_PLAY_CONTROLS_TITLE,
            center_x,
            title_y,
        )
        self._draw_two_columns(
            HOW_TO_PLAY_CONTROLS,
            center_x,
            content_y,
            line_gap,
        )

    def _draw_attack(self) -> None:
        """
        Renderiza a seção de ataque na coluna da direita.
        """
        _, center_x = self._get_controls_and_attack_centers_x()

        title_y = 273
        content_y = 299
        line_gap = 18
        table_offset = 14

        self._draw_section_title(
            HOW_TO_PLAY_ATTACK_TITLE,
            center_x,
            title_y,
        )
        self._draw_text_lines(
            HOW_TO_PLAY_ATTACK_LINES,
            center_x,
            content_y,
            line_gap,
        )

        table_y = content_y + len(HOW_TO_PLAY_ATTACK_LINES) * line_gap + table_offset

        self._draw_two_columns(
            HOW_TO_PLAY_ATTACK_TABLE,
            center_x,
            table_y,
            line_gap,
        )

    def _draw_footer(self) -> None:
        """
        Renderiza as informações exibidas no rodapé da tela.
        """
        footer_y = WINDOW_HEIGHT - 20

        left_surface = self.font_footer.render(
            GAME_MODE_LABEL,
            True,
            COLOR_GRAY,
        )
        left_rect = left_surface.get_rect(
            bottomleft=(24, footer_y),
        )
        self.screen.blit(left_surface, left_rect)

        right_surface = self.font_footer.render(
            APP_VERSION,
            True,
            COLOR_GRAY,
        )
        right_rect = right_surface.get_rect(
            bottomright=(WINDOW_WIDTH - 24, footer_y),
        )
        self.screen.blit(right_surface, right_rect)


def show_how_to_play(screen: pygame.Surface, music_toggle: TextToggle) -> None:
    """
    Função de conveniência para exibir a tela de instruções.
    """
    how_to_play = HowToPlay(screen, music_toggle)
    how_to_play.run()
