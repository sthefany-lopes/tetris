"""
Cliente de rede para comunicação com o servidor via socket.
"""

import json
import queue
import socket
import threading
import logging

logger = logging.getLogger(__name__)


RECV_BUFFER_SIZE = 4096


class NetworkClient:
    """
    Gerencia a conexão com o servidor e a troca de mensagens JSON.
    """

    def __init__(self) -> None:
        """
        Inicializa os atributos de conexão, recebimento de mensagens e thread.
        """
        self.sock: socket.socket | None = None
        self.inbox: queue.Queue[dict] = queue.Queue()
        self._thread: threading.Thread | None = None
        self._alive = False
        self._send_lock = threading.Lock()

    def connect(self, host: str, port: int, timeout: float = 5.0) -> None:
        """
        Estabelece a conexão com o servidor e inicia a leitura de mensagens.
        """
        self.sock = socket.create_connection((host, port), timeout=timeout)
        self.sock.settimeout(None)
        self.sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        self._alive = True
        self._thread = threading.Thread(target=self._read_loop, daemon=True)
        self._thread.start()

    def _read_loop(self) -> None:
        """
        Recebe os dados do servidor e adiciona as mensagens à fila de entrada.
        Linhas vazias ou com JSON inválido são ignoradas.
        Se a conexão for encerrada, adiciona um aviso de desconexão à fila.
        """
        buffer = b""
        try:
            while self._alive:
                chunk = self.sock.recv(RECV_BUFFER_SIZE)
                if not chunk:
                    break
                buffer += chunk
                while b"\n" in buffer:
                    line, buffer = buffer.split(b"\n", 1)
                    if not line.strip():
                        continue
                    try:
                        self.inbox.put(json.loads(line))
                    except json.JSONDecodeError:
                        continue
        except OSError:
            logger.exception("Erro durante a leitura de mensagens.")
        finally:
            self._alive = False
            self.inbox.put({"type": "disconnected"})
            logger.info("Conexão encerrada.")

    def send(self, message: dict) -> bool:
        """
        Envia uma mensagem JSON ao servidor, terminada por uma quebra de linha.

        Retorna `True` se o envio foi concluído e `False` se não houver conexão ou se ocorrer
        um erro de rede.
        """
        if self.sock is None:
            return False

        data = (json.dumps(message) + "\n").encode("utf-8")
        try:
            with self._send_lock:
                self.sock.sendall(data)
            return True
        except OSError:
            logger.exception("Erro ao enviar mensagem ao servidor.")
            return False

    def close(self) -> None:
        """
        Encerra a conexão com o servidor e interrompe a leitura de mensagens.
        Pode ser chamado mais de uma vez sem causar erro.
        """
        self._alive = False

        if self.sock is None:
            return

        try:
            self.sock.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass

        self.sock.close()
        self.sock = None

        logger.info("Conexão com o servidor encerrada.")
