"""
Tela de sala de espera do jogo.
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
from src.ui.components.text_toggle import TextToggle
from src.resources.fonts import get_font

WAITING_ROOM_MESSAGE = "WAITING FOR PLAYER"
WAITING_ROOM_HINT = "Press ESC to cancel"


class WaitingRoom:
    """
    Renderiza e controla a tela de espera por outro jogador.
    """

    def __init__(self, screen: pygame.Surface, music_toggle: TextToggle) -> None:
        """
        Inicializa a sala de espera e seus elementos visuais.
        """
        self.screen = screen
        self.music_toggle = music_toggle
        self.running = True

        self.font_message = get_font(22)
        self.font_hint = get_font(8)
        self.font_footer = get_font(8)

    def _handle_key(self, event: pygame.event.Event) -> None:
        """
        Processa a navegação via teclado.
        """
        if event.key == pygame.K_ESCAPE:
            self.running = False

    def run(self) -> None:
        """
        Executa o loop da sala de espera até o jogador cancelar.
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

                if not self.running:
                    break

            if not self.running:
                break

            self.draw()

            pygame.display.flip()
            clock.tick(FPS)

    def draw(self) -> None:
        """
        Renderiza todos os elementos da tela na janela.
        """
        self.screen.fill(COLOR_BACKGROUND)

        self._draw_message()
        self._draw_hint()

        self.music_toggle.draw(self.screen)

        self._draw_footer()

    def _draw_message(self) -> None:
        """
        Renderiza a mensagem de espera com os pontos animados.
        """
        center_x = WINDOW_WIDTH // 2
        center_y = WINDOW_HEIGHT // 2

        # Mensagem principal
        message_surface = self.font_message.render(
            WAITING_ROOM_MESSAGE,
            True,
            COLOR_WHITE,
        )
        message_rect = message_surface.get_rect(
            center=(center_x, center_y - 20),
        )
        self.screen.blit(message_surface, message_rect)

        # Animação dos pontos da mensagem de espera
        dots_interval_ms = 500
        max_dots = 3

        dots_count = (pygame.time.get_ticks() // dots_interval_ms) % (max_dots + 1)
        dots_surface = self.font_message.render(
            "." * dots_count,
            True,
            COLOR_ACCENT_BLUE,
        )
        dots_rect = dots_surface.get_rect(
            midleft=(message_rect.right + 4, message_rect.centery),
        )
        self.screen.blit(dots_surface, dots_rect)

    def _draw_hint(self) -> None:
        """
        Renderiza a dica de cancelamento abaixo da mensagem.
        """
        center_x = WINDOW_WIDTH // 2
        center_y = WINDOW_HEIGHT // 2

        hint_surface = self.font_hint.render(
            WAITING_ROOM_HINT,
            True,
            COLOR_GRAY,
        )
        hint_rect = hint_surface.get_rect(
            center=(center_x, center_y + 40),
        )
        self.screen.blit(hint_surface, hint_rect)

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


def show_waiting_room(screen: pygame.Surface, music_toggle: TextToggle) -> None:
    """
    Função de conveniência para exibir a sala de espera.
    """
    waiting_room = WaitingRoom(screen, music_toggle)
    waiting_room.run()
