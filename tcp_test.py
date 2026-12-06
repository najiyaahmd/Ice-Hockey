
import socket
import time

from network import encode_message, MessageBuffer

HOST = "127.0.0.1"
PORT = 5555


class TestClient:
    def __init__(self):
        self.socket = socket.create_connection(
            (HOST, PORT),
            timeout=3
        )

        self.buffer = MessageBuffer()
        self.pending = []

    def send(self, message):
        self.socket.sendall(
            encode_message(message)
        )

    def receive(self, message_type, condition=None):
        deadline = time.monotonic() + 3

        while time.monotonic() < deadline:
            while self.pending:
                message = self.pending.pop(0)

                if message.get("type") == message_type:
                    if condition is None or condition(message):
                        return message

            remaining = deadline - time.monotonic()

            if remaining <= 0:
                break

            self.socket.settimeout(remaining)
            data = self.socket.recv(4096)

            if not data:
                break

            self.pending.extend(
                self.buffer.feed(data)
            )

        raise RuntimeError(
            f"Did not receive expected {message_type} message"
        )

    def close(self):
        self.socket.close()


def main():
    player1 = None
    player2 = None
    player3 = None
    replacement = None

    try:
        player1 = TestClient()
        player1.send({"type": "join"})

        welcome1 = player1.receive("welcome")
        assert welcome1["player_id"] == "1"

        print("PASS: Player 1 connected")

        player2 = TestClient()
        player2.send({"type": "join"})

        welcome2 = player2.receive("welcome")
        assert welcome2["player_id"] == "2"

        print("PASS: Player 2 connected")

        state1 = player1.receive(
            "state", lambda state: state["ready"]
        )

        state2 = player2.receive(
            "state", lambda state: state["ready"]
        )

        print("PASS: Both clients receive game states")

        before_tick = state1["tick"]

        player1.receive(
            "state",
            lambda state: state["tick"] > before_tick
        )

        print("PASS: Game simulation advances")

        before_x = state1["players"]["1"]["x"]

        player1.send({
            "type": "input",
            "up": False,
            "down": False,
            "left": False,
            "right": True
        })

        moved1 = player1.receive(
            "state",
            lambda state:
                state["players"]["1"]["x"] > before_x
        )

        player2.receive(
            "state",
            lambda state:
                state["players"]["1"]["x"] > before_x
        )

        player1.send({
            "type": "input",
            "right": False
        })

        print("PASS: Player 1 moves through TCP input")
        print("PASS: Player 2 receives Player 1 movement")

        before_x2 = state2["players"]["2"]["x"]

        player2.send({
            "type": "input",
            "left": True
        })

        moved2 = player2.receive(
            "state",
            lambda state:
                state["players"]["2"]["x"] < before_x2
        )

        player1.receive(
            "state",
            lambda state:
                state["players"]["2"]["x"] < before_x2
        )

        player2.send({
            "type": "input",
            "left": False
        })

        print("PASS: Player 2 moves through TCP input")
        print("PASS: Player 1 receives Player 2 movement")

        player3 = TestClient()
        player3.send({"type": "join"})

        error = player3.receive("error")
        assert error["message"] == "Server is full"

        print("PASS: Third player rejected")

        player3.close()
        player3 = None

        player1.close()
        player1 = None

        player2.receive(
            "state",
            lambda state: not state["ready"]
        )

        print("PASS: Player disconnection detected")

        replacement = TestClient()
        replacement.send({"type": "join"})

        welcome = replacement.receive("welcome")
        assert welcome["player_id"] == "1"

        player2.receive(
            "state", lambda state: state["ready"]
        )

        print("PASS: Disconnected player slot reused")

        print("\nALL 11 TCP INTEGRATION CHECKS PASSED")

    finally:
        for client in (
            player1, player2, player3, replacement
        ):
            if client is not None:
                client.close()


if __name__ == "__main__":
    main()
