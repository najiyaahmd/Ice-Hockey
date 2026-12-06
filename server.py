
import time
from threading import RLock

from game import Game, TICK_RATE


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


if __name__ == "__main__":
    server = GameServer()

    try:
        server.run()
    except KeyboardInterrupt:
        server.stop()
        print("\nServer stopped.")
