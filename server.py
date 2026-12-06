import socket
import time
from threading import RLock, Thread

from game import Game, TICK_RATE
from network import encode_message, MessageBuffer

#allows other computers on accesible network to connect to it
HOST = "0.0.0.0" #server will listen on all available 1pv4 network interfaces
PORT = 5555 #port number 

class GameServer:
    def __init__(self):
        self.game = Game()
        self.tick_rate = TICK_RATE
        self.dt = 1 / self.tick_rate
        self.running = False
        self.lock = RLock()

        self.connected_players = set()

        self.inputs = {
            "1": self.empty_input(),
            "2": self.empty_input()
        }

    @staticmethod
    def empty_input():
        return {
            "up": False,
            "down": False,
            "left": False,
            "right": False
        }

    def register_player(self):
        with self.lock:
            for player_id in ("1", "2"):
                if player_id not in self.connected_players:
                    self.connected_players.add(player_id)
                    self.inputs[player_id] = self.empty_input()

                    print(f"Player {player_id} connected.")

                    if len(self.connected_players) == 2:
                        if self.game.status == "waiting":
                            self.game.status = "playing"
                            print("Both players connected. Game started!")

                    return player_id

            print("Server is full.")
            return None

    def disconnect_player(self, player_id): #removes player and clears input
        with self.lock:
            if player_id in self.connected_players:
                self.connected_players.remove(player_id)
                self.inputs[player_id] = self.empty_input()

                print(f"Player {player_id} disconnected.")

    def set_input(self, player_id, data): #accepts and validates movement commands
        with self.lock:
            if player_id not in self.connected_players:
                return False

            if not isinstance(data, dict):
                return False

            validated = self.empty_input()

            for direction in validated:
                value = data.get(direction, False)

                if not isinstance(value, bool):
                    return False

                validated[direction] = value

            self.inputs[player_id] = validated
            return True

    def update(self): #advances the game by one tick
        with self.lock:
            if len(self.connected_players) == 2:
                self.game.update(self.inputs, self.dt)

    def get_state(self): #retrieves authoritative game state
        with self.lock:
            state = self.game.get_state()

            state["connected_players"] = sorted(
                self.connected_players
            )

            state["ready"] = (
                len(self.connected_players) == 2
            )

            return state

    def restart(self): #resets match
        with self.lock:
            self.game.restart()

            self.inputs = {
                "1": self.empty_input(),
                "2": self.empty_input()
            }

    def run(self): #updates game continuously
        self.running = True
        next_tick = time.monotonic()

        print(f"Server running at {self.tick_rate} Hz.")

        try:
            while self.running:
                self.update()

                next_tick += self.dt
                remaining = next_tick - time.monotonic()

                if remaining > 0:
                    time.sleep(remaining)
                else:
                    next_tick = time.monotonic()

        finally:
            self.running = False

    def stop(self): #stops server loop
        self.running = False

class TCPGameServer:
    def __init__(self, host=HOST, port=PORT):
        self.host = host
        self.port = port
        self.game_server = GameServer()
        self.server_socket = None

        self.running = False #controls whether TCP server keeps runing
        self.clients = {} #stores aockets associated with the player IDs
        self.clients_lock = RLock() #protects the client dictionary from simultaneous thread access

        self.game_thread = None #stores thread responsible for running 
        self.active_sockets = set() #tracks accepted connections including clients that havent sent join msg yet
    
    def start(self):
        self.server_socket = socket.socket(
            socket.AF_INET,  #IPv4 addressing
            socket.SOCK_STREAM #TCP stream communication
        )

        self.server_socket.setsockopt(
            socket.SOL_SOCKET,
            socket.SO_REUSEADDR, #allow server address to be reused
            1
        )

        self.server_socket.bind( #assosciates socket with out address and port
            (self.host, self.port)
        )

        self.server_socket.listen(2) #requests backlog of 2 pending connections
        
        self.running = True

        self.game_thread = Thread(
            target=self.game_loop,
            daemon=True
        )

        self.game_thread.start()
        print(f"TCP server listening on {self.host}:{self.port}")


    def game_loop(self):
        dt = self.game_server.dt
        next_tick = time.monotonic()

        print(
            f"Game simulation running at "
            f"{self.game_server.tick_rate} Hz."
        )

        #each iteration:
            # updates authoritative game using latest player inputs
            #broadcasts resulting game to clients
            #wait until next scheduled tick (60 a second) 
        while self.running:
            self.game_server.update()
            self.broadcast_state()

            next_tick += dt
            #time.monotic() provides steadily increasing clock that isnt affected by changes to computer system time
            remaining = next_tick - time.monotonic() 

            if remaining > 0:
                time.sleep(remaining)
            else:
                next_tick = time.monotonic()


    def broadcast_state(self):
        state = self.game_server.get_state()
        message = encode_message(state)

        with self.clients_lock:
            clients = list(self.clients.items())

        for player_id, client_socket in clients:
            try:
                client_socket.sendall(message)

            except OSError:
                try:
                    client_socket.shutdown(
                        socket.SHUT_RDWR
                    )
                except OSError:
                    pass

    
    def accept_connections(self):
        while self.running:
            try:
                client_socket, address = (
                    self.server_socket.accept()
                )

            except OSError:
                if self.running:
                    raise
                break

            client_socket.settimeout(1.0)

            with self.clients_lock:
                if not self.running:
                    client_socket.close()
                    break

                self.active_sockets.add(client_socket)

            print(f"New TCP connection from {address}")

            client_thread = Thread(
                target=self.handle_client,
                args=(client_socket, address),
                daemon=True
            )

            client_thread.start()


    def handle_client(self, client_socket, address):
        player_id = None
        buffer = MessageBuffer()

        try:
            while self.running:
                try:
                    data = client_socket.recv(4096)

                except socket.timeout:
                    continue

                if not data:
                    break

                messages = buffer.feed(data)

                for message in messages:
                    message_type = message.get("type")

                    if player_id is None:
                        if message_type != "join":
                            client_socket.sendall(
                                encode_message({
                                    "type": "error",
                                    "message": "Join first"
                                })
                            )
                            return

                        player_id = (
                            self.game_server.register_player()
                        )

                        if player_id is None:
                            client_socket.sendall(
                                encode_message({
                                    "type": "error",
                                    "message": "Server is full"
                                })
                            )
                            return

                        client_socket.sendall(
                            encode_message({
                                "type": "welcome",
                                "player_id": player_id
                            })
                        )

                        with self.clients_lock:
                            if not self.running:
                                return

                            self.clients[player_id] = (
                                client_socket
                            )

                        print(
                            f"Assigned player {player_id} "
                            f"to {address}"
                        )

                    elif message_type == "input":
                        self.game_server.set_input(
                            player_id, message
                        )

                    elif message_type == "restart":
                        self.game_server.restart()

                        with self.game_server.lock:
                            if (
                                len(self.game_server.connected_players) == 2
                                and self.game_server.game.status == "waiting"
                            ):
                                self.game_server.game.status = "playing"

        except (OSError, ValueError) as error:
            if self.running:
                print(f"Client connection error: {error}")

        finally:
            with self.clients_lock:
                self.active_sockets.discard(client_socket)

                if player_id is not None:
                    self.clients.pop(player_id, None)

                    self.game_server.disconnect_player(
                        player_id
                    )

            client_socket.close()

            print(f"Connection closed: {address}")

    
    def stop(self):
        self.running = False

        if self.server_socket is not None:
            self.server_socket.close()
            self.server_socket = None

        with self.clients_lock:
            sockets = list(self.active_sockets)

        for client_socket in sockets:
            try:
                client_socket.shutdown(
                    socket.SHUT_RDWR
                )
            except OSError:
                pass

            client_socket.close()

        if self.game_thread is not None:
            self.game_thread.join(timeout=3)

        print("TCP server stopped.")


if __name__ == "__main__":
    server = TCPGameServer()

    try:
        server.start()
        server.accept_connections()

    except KeyboardInterrupt:
        pass
    
    finally:
        server.stop()