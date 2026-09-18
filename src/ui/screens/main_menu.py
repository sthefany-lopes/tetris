"""
Tela inicial do jogo.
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
    COLOR_PIECE_CYAN,
    COLOR_PIECE_PURPLE,
    COLOR_PIECE_PINK,
    COLOR_PIECE_YELLOW,
    APP_VERSION,
    GAME_TITLE,
    GAME_SUBTITLE,
    GAME_TAGLINE,
    MENU_LABEL_PLAY_ONLINE,
    MENU_LABEL_TRAINING,
    MENU_LABEL_HOW_TO_PLAY,
    MENU_LABEL_EXIT,
    MENU_LABEL_MUSIC_ON,
    MENU_LABEL_MUSIC_OFF,
    FOOTER_LEFT_TEXT,
)
from src.ui.components.button import Button
from src.ui.components.text_toggle import TextToggle
from src.resources.fonts import get_font
from src.resources.music import play_music, pause_music, unpause_music


class MainMenu:
    """
    Renderiza e controla a tela inicial do jogo.
    """

    def __init__(self, screen: pygame.Surface) -> None:
        """
        Inicializa o menu principal e seus elementos visuais.
        """
        self.screen = screen
        self.running = True

        self.font_title = get_font(58)
        self.font_subtitle = get_font(14)
        self.font_tagline = get_font(8)
        self.font_button = get_font(11)
        self.font_footer = get_font(8)

        self.buttons = self._create_buttons()
        self.music_toggle = self._create_music_toggle()

        self.selected_index = 0
        self.last_mouse_position = pygame.mouse.get_pos()
        self._sync_selection()

        play_music()

    def _create_buttons(self) -> list[Button]:
        """
        Cria e configura os botões do menu principal.
        """
        button_width = 560
        button_height = 48
        button_gap = 14

        start_x = (WINDOW_WIDTH - button_width) // 2
        start_y = 260

        labels = [
            (MENU_LABEL_PLAY_ONLINE, self.on_play_online),
            (MENU_LABEL_TRAINING, self.on_training),
            (MENU_LABEL_HOW_TO_PLAY, self.on_how_to_play),
            (MENU_LABEL_EXIT, self.on_exit),
        ]

        buttons = []

        for index, (label, callback) in enumerate(labels):
            rect = pygame.Rect(
                start_x,
                start_y + index * (button_height + button_gap),
                button_width,
                button_height,
            )

            buttons.append(
                Button(
                    rect,
                    label,
                    self.font_button,
                    callback,
                )
            )

        return buttons

    def _create_music_toggle(self) -> TextToggle:
        """
        Cria o texto de alternância de música exibido no canto superior direito.
        """
        return TextToggle(
            font=self.font_footer,
            label_on=MENU_LABEL_MUSIC_ON,
            label_off=MENU_LABEL_MUSIC_OFF,
            color_on=COLOR_WHITE,
            color_off=COLOR_GRAY,
            topright=(WINDOW_WIDTH - 24, 24),
            callback=self._on_music_toggle,
        )

    def _on_music_toggle(self, enabled: bool) -> None:
        """
        Liga ou desliga a música de fundo.
        """
        if enabled:
            unpause_music()
        else:
            pause_music()

    def on_play_online(self) -> None:
        """
        Inicia a ação para entrar no modo multiplayer online.
        """
        print("[Menu] 'Play Online' selecionado")
        # TODO: transicionar para a tela de partida

    def on_training(self) -> None:
        """
        Inicia a ação para entrar no modo de treinamento.
        """
        print("[Menu] 'Training' selecionado")
        # TODO: transicionar para o modo treino

    def on_how_to_play(self) -> None:
        """
        Inicia a ação para exibir as instruções do jogo.
        """
        print("[Menu] 'How to Play' selecionado")
        # TODO: transicionar para a tela de instruções

    def on_exit(self) -> None:
        """
        Encerra a execução do menu principal.
        """
        self.running = False

    def _sync_selection(self) -> None:
        """
        Aplica o índice selecionado ao estado dos botões.
        """
        for index, button in enumerate(self.buttons):
            button.selected = index == self.selected_index

    def _move_selection(self, step: int) -> None:
        """
        Move a seleção para cima ou para baixo de forma circular.
        """
        total = len(self.buttons)

        if total == 0:
            return

        self.selected_index = (self.selected_index + step) % total

        self._sync_selection()

    def _handle_key(self, event: pygame.event.Event) -> None:
        """
        Processa a navegação e a confirmação via teclado.
        """
        if event.key in (pygame.K_DOWN, pygame.K_s):
            self._move_selection(1)

        elif event.key in (pygame.K_UP, pygame.K_w):
            self._move_selection(-1)

        elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
            self.buttons[self.selected_index].activate()

        elif event.key == pygame.K_ESCAPE:
            self.running = False

    def _handle_mouse_motion(self, mouse_position: tuple[int, int]) -> None:
        """
        Sincroniza a seleção com o botão sob o cursor do mouse.

        A seleção só é alterada quando o mouse realmente se move, para que
        um cursor parado sobre um botão não sobrescreva a navegação feita
        pelo teclado a cada frame.
        """
        if mouse_position == self.last_mouse_position:
            return

        self.last_mouse_position = mouse_position

        for index, button in enumerate(self.buttons):
            if button.rect.collidepoint(mouse_position):
                self.selected_index = index
                break

        self._sync_selection()

    def run(self) -> None:
        """
        Executa o loop principal do menu e processa os eventos.
        """
        clock = pygame.time.Clock()

        while self.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False

                elif event.type == pygame.KEYDOWN:
                    self._handle_key(event)

                self.music_toggle.handle_event(event)

                for button in self.buttons:
                    button.handle_event(event)

                if not self.running:
                    break

            if not self.running:
                break

            mouse_position = pygame.mouse.get_pos()

            self._handle_mouse_motion(mouse_position)

            for button in self.buttons:
                button.update_hover(mouse_position)

            self.draw()

            pygame.display.flip()
            clock.tick(FPS)

    def draw(self) -> None:
        """
        Renderiza todos os elementos do menu na tela.
        """
        self.screen.fill(COLOR_BACKGROUND)

        self._draw_header()

        for button in self.buttons:
            button.draw(self.screen)

        self.music_toggle.draw(self.screen)

        self._draw_footer()

    def _draw_header(self) -> None:
        """
        Renderiza o cabeçalho, o título e os elementos decorativos.
        """
        center_x = WINDOW_WIDTH // 2

        # Quadrados coloridos representando peças do Tetris
        square_size = 24
        square_gap = 8

        colors = [
            COLOR_PIECE_CYAN,
            COLOR_PIECE_PURPLE,
            COLOR_PIECE_PINK,
            COLOR_PIECE_YELLOW,
        ]

        total_width = len(colors) * square_size + (len(colors) - 1) * square_gap

        start_x = center_x - total_width // 2
        squares_y = 52

        for index, color in enumerate(colors):
            rect = pygame.Rect(
                start_x + index * (square_size + square_gap),
                squares_y,
                square_size,
                square_size,
            )

            pygame.draw.rect(
                self.screen,
                color,
                rect,
                border_radius=2,
            )

        # Título principal
        title_surface = self.font_title.render(
            GAME_TITLE,
            True,
            COLOR_WHITE,
        )

        title_rect = title_surface.get_rect(
            center=(center_x, 120),
        )

        self.screen.blit(title_surface, title_rect)

        # Subtítulo
        subtitle_surface = self.font_subtitle.render(
            GAME_SUBTITLE,
            True,
            COLOR_ACCENT_BLUE,
        )

        subtitle_rect = subtitle_surface.get_rect(
            center=(center_x, 160),
        )

        self.screen.blit(subtitle_surface, subtitle_rect)

        # Frase abaixo do subtítulo
        tagline_surface = self.font_tagline.render(
            GAME_TAGLINE,
            True,
            COLOR_GRAY,
        )

        tagline_rect = tagline_surface.get_rect(
            center=(center_x, 184),
        )

        self.screen.blit(tagline_surface, tagline_rect)

    def _draw_footer(self) -> None:
        """
        Renderiza as informações exibidas no rodapé da tela.
        """
        left_surface = self.font_footer.render(
            FOOTER_LEFT_TEXT,
            True,
            COLOR_GRAY,
        )

        self.screen.blit(
            left_surface,
            (24, WINDOW_HEIGHT - 30),
        )

        right_surface = self.font_footer.render(
            APP_VERSION,
            True,
            COLOR_GRAY,
        )

        right_rect = right_surface.get_rect(
            bottomright=(
                WINDOW_WIDTH - 24,
                WINDOW_HEIGHT - 14,
            ),
        )

        self.screen.blit(right_surface, right_rect)


def show_main_menu(screen: pygame.Surface) -> None:
    """
    Função de conveniência para exibir o menu principal.
    """
    main_menu = MainMenu(screen)
    main_menu.run()
