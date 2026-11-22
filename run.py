"""
Atalhos para iniciar o servidor ou o cliente.

Comandos disponíveis:
    Servidor:
        python run.py server [--host HOST] [--port PORTA] [--log-level NÍVEL]
    Cliente:
        python run.py client [--host HOST] [--port PORTA] [--log-level NÍVEL]

Exemplos de uso:
    Iniciar o servidor com as configurações padrão:
        python run.py server
    Iniciar o servidor com logs detalhados:
        python run.py server --log-level DEBUG
    Iniciar o servidor com host e porta personalizados:
        python run.py server --host 127.0.0.1 --port 8080
    Iniciar o cliente com as configurações padrão:
        python run.py client
    Iniciar o cliente com logs detalhados:
        python run.py client --log-level DEBUG
    Iniciar o cliente apontando para um servidor específico:
        python run.py client --host 192.168.0.10 --port 8080

Parâmetros do servidor:
    --host:
        Endereço de rede no qual o servidor ficará disponível.
        Padrão: 127.0.0.1.
    --port:
        Porta utilizada pelo servidor.
        Padrão: 5000.
    --log-level:
        Nível de detalhe dos logs.
        Opções: DEBUG, INFO, WARNING, ERROR, CRITICAL.
        Padrão: INFO.

Parâmetros do cliente:
    --host:
        Endereço do servidor ao qual o cliente se conecta.
        Padrão: 127.0.0.1.
    --port:
        Porta do servidor.
        Padrão: 5000.
    --log-level:
        Nível de detalhe dos logs.
        Opções: DEBUG, INFO, WARNING, ERROR, CRITICAL.
        Padrão: INFO.
"""

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main() -> None:
    """
    Executa o servidor ou o cliente com o ambiente correto.
    """
    if len(sys.argv) < 2 or sys.argv[1] not in ("server", "client"):
        print(__doc__)
        sys.exit(1)

    target, extra_args = sys.argv[1], sys.argv[2:]
    env = {
        **os.environ,
        "PYTHONPATH": str(ROOT),
    }

    if target == "server":
        command = [sys.executable, "-m", "server.main", *extra_args]
        cwd = ROOT
    else:
        command = [sys.executable, "main.py", *extra_args]
        cwd = ROOT / "client"

    try:
        sys.exit(
            subprocess.run(
                command,
                cwd=cwd,
                env=env,
            ).returncode
        )
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
