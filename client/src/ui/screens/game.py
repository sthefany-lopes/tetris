"""
Tela da partida responsável pelo jogo local, pela comunicação com o servidor e pelo resultado.
"""

import logging

import pygame

from shared.protocol import make_attack, make_game_over, make_state
from src.game.controls import Controls
from src.game.player_game import PlayerGame
from src.network.client import NetworkClient
from src.network.message_handler import (
    Disconnected,
    GameEnded,
    GarbageReceived,
    NetworkEvent,
    OpponentLeft,
    OpponentState,
    ServerError,
    drain_events,
)
from src.resources.fonts import get_font
from src.settings import COLOR_BACKGROUND, COLOR_GRAY, FPS
from src.ui.components.footer import draw_footer
from src.ui.components.text_toggle import TextToggle
from src.ui.renderers.game_renderer import GameRenderer

logger = logging.getLogger(__name__)


# Fases da partida
PHASE_COUNTDOWN = "countdown"
PHASE_PLAYING = "playing"
PHASE_LOST = "lost"
PHASE_FINISHED = "finished"


# Configurações de tempo
COUNTDOWN_SECONDS = 3
STATE_SEND_INTERVAL = 0.1
LEAVE_CONFIRM_SECONDS = 2.0
MAX_FRAME_TIME = 0.1


# Cores
COLOR_WIN = (90, 220, 120)
COLOR_LOSE = (240, 80, 80)


# Textos
GAME_RESULT_WIN_TITLE = "YOU WIN"
GAME_RESULT_LOSE_TITLE = "YOU LOSE"
GAME_RESULT_DISCONNECTED_TITLE = "DISCONNECTED"

GAME_RESULT_OPPONENT_LEFT_SUBTITLE = "Your opponent left the match"
GAME_RESULT_CONNECTION_LOST_SUBTITLE = "Connection to the server lost"
GAME_RESULT_OPPONENT_TOPPED_OUT_SUBTITLE = "Your opponent's stack reached the top"
GAME_RESULT_PLAYER_TOPPED_OUT_SUBTITLE = "Your stack reached the top"

GAME_OVER_TITLE = "GAME OVER"
GAME_OVER_LINES = ["Waiting for the result"]

GAME_LEAVE_HINT = "Press ESC again to leave the match"
GAME_CONTINUE_HINT = "Press ENTER to return to the menu"


class GameScreen:
    """
    Executa uma partida online até o seu término.
    """

    def __init__(
        self,
        screen: pygame.Surface,
        music_toggle: TextToggle,
        network: NetworkClient,
        seed: int,
        player_id: int,
    ) -> None:
        """
        Prepara o jogo local com a semente recebida do servidor.
        """
        self.screen = screen
        self.music_toggle = music_toggle
        self.network = network
        self.player_id = player_id
        self.running = True

        self.game = PlayerGame(seed)
        self.controls = Controls()
        self.renderer = GameRenderer(screen)

        self.font_footer = get_font(8)
        self.font_hint = get_font(8)

        self.phase = PHASE_COUNTDOWN
        self.opponent: OpponentState | None = None
        self.result: tuple[str, str, tuple[int, int, int]] | None = None

        self._countdown_started = pygame.time.get_ticks()
        self._since_state_sent = 0.0
        self._leave_requested_at: int | None = None

    def run(self) -> None:
        """
        Executa o loop da partida até o jogador voltar ao menu principal.
        """
        clock = pygame.time.Clock()

        while self.running:
            frame_time = min(clock.tick(FPS) / 1000.0, MAX_FRAME_TIME)

            self._handle_events()
            if not self.running:
                break

            self._process_network()
            self._update(frame_time)

            self.draw()
            pygame.display.flip()

    def _handle_events(self) -> None:
        """
        Processa os eventos do jogo.
        """
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.event.post(pygame.event.Event(pygame.QUIT))
                self.running = False
                return

            if event.type == pygame.KEYDOWN:
                self._handle_key(event)

            self.music_toggle.handle_event(event)

    def _handle_key(self, event: pygame.event.Event) -> None:
        """
        Processa o teclado conforme a fase da partida.
        """
        if event.key == pygame.K_ESCAPE:
            self._handle_escape()
        elif self.phase == PHASE_FINISHED:
            if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                self.running = False
        elif self.phase == PHASE_PLAYING:
            self.controls.handle_keydown(event.key, self.game)

    def _handle_escape(self) -> None:
        """
        Sai da partida.

        Durante o jogo, exige que ESC seja pressionado duas vezes.
        """
        if self.phase == PHASE_FINISHED:
            self.running = False
            return

        if self._is_leave_pending():
            self.running = False
        else:
            self._leave_requested_at = pygame.time.get_ticks()

    def _is_leave_pending(self) -> bool:
        """
        Indica se o primeiro ESC foi pressionado há pouco tempo.
        """
        if self._leave_requested_at is None:
            return False

        elapsed = pygame.time.get_ticks() - self._leave_requested_at
        return elapsed <= LEAVE_CONFIRM_SECONDS * 1000

    def _process_network(self) -> None:
        """
        Consome os eventos recebidos do servidor.
        """
        for event in drain_events(self.network.inbox):
            self._handle_event(event)

    def _handle_event(self, event: NetworkEvent) -> None:
        """
        Reage a um evento do servidor.
        """
        if self.phase == PHASE_FINISHED:
            return

        if isinstance(event, OpponentState):
            self.opponent = event
        elif isinstance(event, GarbageReceived):
            self._on_garbage(event)
        elif isinstance(event, GameEnded):
            self._on_game_end(event)
        elif isinstance(event, OpponentLeft):
            self._finish(
                GAME_RESULT_WIN_TITLE,
                GAME_RESULT_OPPONENT_LEFT_SUBTITLE,
                COLOR_WIN,
            )
        elif isinstance(event, Disconnected):
            self._finish(
                GAME_RESULT_DISCONNECTED_TITLE,
                GAME_RESULT_CONNECTION_LOST_SUBTITLE,
                COLOR_LOSE,
            )
        elif isinstance(event, ServerError):
            logger.warning("Erro do servidor: %s.", event.reason)

    def _on_garbage(self, event: GarbageReceived) -> None:
        """
        Enfileira o lixo enviado pelo adversário.
        """
        if self.phase in (PHASE_COUNTDOWN, PHASE_PLAYING):
            self.game.receive_garbage(event.lines, event.hole_seed)

    def _on_game_end(self, event: GameEnded) -> None:
        """
        Exibe o resultado final informado pelo servidor.
        """
        if event.winner == self.player_id:
            self._finish(
                GAME_RESULT_WIN_TITLE,
                GAME_RESULT_OPPONENT_TOPPED_OUT_SUBTITLE,
                COLOR_WIN,
            )
        else:
            self._finish(
                GAME_RESULT_LOSE_TITLE,
                GAME_RESULT_PLAYER_TOPPED_OUT_SUBTITLE,
                COLOR_LOSE,
            )

    def _finish(
        self,
        title: str,
        subtitle: str,
        color: tuple[int, int, int],
    ) -> None:
        """
        Encerra a partida e guarda a mensagem de resultado.
        """
        self.phase = PHASE_FINISHED
        self.result = (title, subtitle, color)

    def _update(self, delta_time: float) -> None:
        """
        Avança a contagem regressiva, o jogo local e o envio de mensagens.
        """
        if self.phase == PHASE_COUNTDOWN:
            elapsed = pygame.time.get_ticks() - self._countdown_started
            if elapsed >= COUNTDOWN_SECONDS * 1000:
                self.phase = PHASE_PLAYING
            self._send_state(delta_time)
            return

        if self.phase != PHASE_PLAYING:
            return

        self.controls.update(delta_time, self.game)
        self.game.update(delta_time)

        attack = self.game.pop_attack()
        if attack > 0:
            self.network.send(make_attack(attack))

        if self.game.game_over:
            self.network.send(make_game_over())
            self.phase = PHASE_LOST
            return

        self._send_state(delta_time)

    def _send_state(self, delta_time: float) -> None:
        """
        Envia o estado do jogo ao servidor.
        """
        self._since_state_sent += delta_time

        if self.game.dirty and self._since_state_sent >= STATE_SEND_INTERVAL:
            self.network.send(
                make_state(
                    self.game.snapshot(),
                    self.game.score,
                    self.game.next_piece,
                )
            )
            self.game.dirty = False
            self._since_state_sent = 0.0

    def draw(self) -> None:
        """
        Renderiza a tela da partida.
        """
        self.screen.fill(COLOR_BACKGROUND)

        self.renderer.draw_game(self.game, self.opponent)

        if self.phase == PHASE_COUNTDOWN:
            elapsed_ms = pygame.time.get_ticks() - self._countdown_started
            remaining_ms = COUNTDOWN_SECONDS * 1000 - elapsed_ms
            self.renderer.draw_countdown(
                str(max(1, -(-remaining_ms // 1000))),
            )
        elif self.phase == PHASE_LOST:
            self.renderer.draw_overlay(
                GAME_OVER_TITLE,
                GAME_OVER_LINES,
                COLOR_LOSE,
            )
        elif self.phase == PHASE_FINISHED and self.result is not None:
            title, subtitle, color = self.result
            self.renderer.draw_overlay(title, [subtitle, GAME_CONTINUE_HINT], color)

        if self.phase != PHASE_FINISHED and self._is_leave_pending():
            hint = self.font_hint.render(GAME_LEAVE_HINT, True, COLOR_GRAY)
            self.screen.blit(
                hint,
                hint.get_rect(center=(self.screen.get_width() // 2, 24)),
            )

        self.music_toggle.draw(self.screen)

        draw_footer(self.screen, self.font_footer)


def show_game(
    screen: pygame.Surface,
    music_toggle: TextToggle,
    network: NetworkClient,
    seed: int,
    player_id: int,
) -> None:
    """
    Função de conveniência para exibir a partida.
    """
    game_screen = GameScreen(screen, music_toggle, network, seed, player_id)
    game_screen.run()
