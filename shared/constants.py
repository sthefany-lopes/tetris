"""
Constantes do jogo compartilhadas entre cliente e servidor.
"""

# Tabuleiro
BOARD_COLUMNS = 10
BOARD_ROWS = 20


# Peças
PIECE_TYPES = ["I", "O", "T", "S", "Z", "J", "L"]


# Linhas de lixo enviadas ao adversário, por quantidade de linhas limpas
ATTACK_TABLE = {2: 1, 3: 2, 4: 4}
