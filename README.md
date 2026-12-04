# Tetris

A competitive multiplayer Tetris game developed in Python using the Pygame library. The game supports two players over a TCP network, with synchronized Tetromino sequences, individual controls, real-time gameplay, and an attack system that sends garbage lines to the opponent's board.

The server is responsible for generating the initial random seed, synchronizing the sequence of pieces, forwarding garbage-line attacks, and managing the game state to ensure a fair and consistent match between both players.

![Main menu](docs/images/main_menu.jpg)
![Gameplay](docs/images/gameplay.jpg)

## Requirements

- Ubuntu Linux
- Python 3.12 or 3.13 (with the `venv` module)
- `pip`
- `git`

Check your Python version:

```bash
python3 --version
```

Ubuntu 24.04 ships with Python 3.12 by default. Install the required packages:

```bash
sudo apt update
sudo apt install git python3-venv python3-pip
```

## Installation

**1. Clone the repository and enter its folder:**

```bash
git clone https://github.com/sthefany-lopes/tetris.git
cd tetris
```

**2. Create the virtual environment:**

```bash
python3 -m venv .venv
```

**3. Activate the virtual environment:**

```bash
source .venv/bin/activate
```

Once activated, your terminal prompt will show `(.venv)` at the beginning. To leave the environment later, run `deactivate`.

**4. Install the dependencies:**

```bash
pip install -r requirements.txt
```

## Running the game

All commands below must be run from the project root, with the virtual environment activated.

### Seeing all available commands

Running `run.py` without arguments prints the full usage guide (commands, options, defaults, and examples):

```bash
python run.py
```

### Choose how to start

A match needs **one server** and **two clients**. Start the server first, then open the clients.

#### Option A: Start as server

```bash
python run.py server
```

#### Option B: Start as client

```bash
python run.py client
```

Run this command once per player (in two separate terminals, or on two different machines).

### Options

Both commands accept the same options:

| Option | Description | Default |
| --- | --- | --- |
| `--host` | Address the server listens on (server) or the address of the server to connect to (client). | `127.0.0.1` |
| `--port` | Port used by the server. | `5000` |
| `--log-level` | Log verbosity. Accepts `DEBUG`, `INFO`, `WARNING`, `ERROR` or `CRITICAL`. | `INFO` |

### Examples

Play locally (all on the same machine):

```bash
# Terminal 1
python run.py server

# Terminal 2
python run.py client

# Terminal 3
python run.py client
```

Play over a network (server on one machine, clients on others):

```bash
# On the server machine (listen on all network interfaces)
python run.py server --host 0.0.0.0 --port 8080

# On each player's machine (use the server's IP address)
python run.py client --host 192.168.0.10 --port 8080
```

Run with detailed logs:

```bash
python run.py server --log-level DEBUG
python run.py client --log-level DEBUG
```

## Links

- [Pygame Documentation](https://www.pygame.org/docs/)
