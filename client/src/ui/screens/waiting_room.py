"""
Tela de sala de espera do jogo.
"""

import pygame

from src.network.client import NetworkClient
from src.network.matchmaking import MatchStatus, Matchmaker
from src.resources.fonts import get_font
from src.settings import (
    WINDOW_WIDTH,
    WINDOW_HEIGHT,
    FPS,
    COLOR_BACKGROUND,
    COLOR_WHITE,
    COLOR_GRAY,
    COLOR_ACCENT_BLUE,
)
from src.ui.components.footer import draw_footer
from src.ui.components.text_toggle import TextToggle

# Textos
STATUS_MESSAGES = {
    MatchStatus.CONNECTING: "CONNECTING",
    MatchStatus.WAITING: "WAITING FOR PLAYER",
    MatchStatus.MATCHED: "WAITING FOR PLAYER",
    MatchStatus.FAILED: "CONNECTION FAILED",
    MatchStatus.LOST: "CONNECTION LOST",
}

WAITING_ROOM_HINT = "Press ESC to cancel"
WAITING_ROOM_BACK_HINT = "Press ESC to go back"


# Status de erro
ERROR_STATUSES = {
    MatchStatus.FAILED,
    MatchStatus.LOST,
}


class WaitingRoom:
    """
    Exibe o andamento da busca por um adversário.
    """

    def __init__(self, screen: pygame.Surface, music_toggle: TextToggle) -> None:
        self.screen = screen
        self.music_toggle = music_toggle
        self.running = True

        self.font_message = get_font(22)
        self.font_hint = get_font(8)
        self.font_footer = get_font(8)

        self.matchmaker = Matchmaker()
        self.matchmaker.start()

        self.result: tuple[NetworkClient, int, int] | None = None

    def run(self) -> None:
        """
        Executa o loop até o jogador cancelar ou um adversário ser encontrado.
        """
        clock = pygame.time.Clock()

        try:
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

                self._check_match()
                if not self.running:
                    break

                self.draw()

                pygame.display.flip()
                clock.tick(FPS)
        finally:
            self.matchmaker.cancel()

    def _handle_key(self, event: pygame.event.Event) -> None:
        """
        Processa a navegação via teclado.
        """
        if event.key == pygame.K_ESCAPE:
            self.running = False

    def _check_match(self) -> None:
        """
        Encerra a tela quando uma partida é encontrada.
        """
        match = self.matchmaker.poll()
        if match is not None:
            self.result = (match.client, match.seed, match.player_id)
            self.running = False

    def draw(self) -> None:
        """
        Renderiza todos os elementos da tela na janela.
        """
        self.screen.fill(COLOR_BACKGROUND)

        status = self.matchmaker.status
        self._draw_message(status)
        self._draw_hint(status)

        self.music_toggle.draw(self.screen)
        draw_footer(self.screen, self.font_footer)

    def _draw_message(self, status: MatchStatus) -> None:
        """
        Renderiza a mensagem de estado, com pontos animados enquanto aguarda.
        """
        center_x = WINDOW_WIDTH // 2
        center_y = WINDOW_HEIGHT // 2

        message_surface = self.font_message.render(
            STATUS_MESSAGES[status],
            True,
            COLOR_WHITE,
        )
        message_rect = message_surface.get_rect(center=(center_x, center_y - 20))
        self.screen.blit(message_surface, message_rect)

        if status in ERROR_STATUSES:
            return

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

    def _draw_hint(self, status: MatchStatus) -> None:
        """
        Renderiza a dica de cancelamento abaixo da mensagem.
        """
        hint_surface = self.font_hint.render(
            WAITING_ROOM_BACK_HINT if status in ERROR_STATUSES else WAITING_ROOM_HINT,
            True,
            COLOR_GRAY,
        )
        hint_rect = hint_surface.get_rect(
            center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 40),
        )
        self.screen.blit(hint_surface, hint_rect)


def show_waiting_room(
    screen: pygame.Surface,
    music_toggle: TextToggle,
) -> tuple[NetworkClient, int, int] | None:
    """
    Exibe a sala de espera e retorna a conexão, a semente e o identificador do
    jogador quando uma partida é encontrada, ou `None` se for cancelada.
    """
    waiting_room = WaitingRoom(screen, music_toggle)
    waiting_room.run()
    return waiting_room.result
