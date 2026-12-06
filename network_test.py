#automatically tests whether the server and message handling function work

import unittest
import time
import threading

from server import GameServer
from network import (
    encode_message,
    decode_message,
    MessageBuffer
)


class ServerTests(unittest.TestCase):

    def setUp(self):
        self.server = GameServer()

    def connect_players(self):
        self.server.register_player()
        self.server.register_player()

    def test_player_registration(self):
        self.assertEqual(
            self.server.register_player(), "1"
        )
        self.assertEqual(
            self.server.register_player(), "2"
        )
        self.assertIsNone(
            self.server.register_player()
        )

    def test_valid_input(self):
        self.server.register_player()

        accepted = self.server.set_input(
            "1", {"right": True}
        )

        self.assertTrue(accepted)
        self.assertTrue(
            self.server.inputs["1"]["right"]
        )

    def test_invalid_input(self):
        self.server.register_player()

        self.assertFalse(
            self.server.set_input(
                "1", {"right": "invalid"}
            )
        )

        self.assertFalse(
            self.server.set_input("3", {"up": True})
        )

    def test_player_movement(self):
        self.connect_players()

        before = self.server.get_state()["players"]["1"]["x"]

        self.server.set_input(
            "1", {"right": True}
        )

        for _ in range(10):
            self.server.update()

        after = self.server.get_state()["players"]["1"]["x"]

        self.assertGreater(after, before)

    def test_second_player_movement(self):
        self.connect_players()

        before = self.server.get_state()["players"]["2"]["x"]

        self.server.set_input(
            "2", {"left": True}
        )

        for _ in range(10):
            self.server.update()

        after = self.server.get_state()["players"]["2"]["x"]

        self.assertLess(after, before)

    def test_game_state(self):
        state = self.server.get_state()

        for key in (
            "type", "tick", "players",
            "puck", "status", "winner"
        ):
            self.assertIn(key, state)

    def test_disconnection(self):
        self.connect_players()

        self.server.set_input(
            "1", {"right": True}
        )

        self.server.disconnect_player("1")

        self.assertNotIn(
            "1", self.server.connected_players
        )

        self.assertFalse(
            self.server.inputs["1"]["right"]
        )

        self.assertFalse(
            self.server.get_state()["ready"]
        )

        self.assertEqual(
            self.server.register_player(), "1"
        )

    def test_wait_for_players(self):
        self.server.register_player()

        before = self.server.get_state()["tick"]

        self.server.update()

        self.assertEqual(
            self.server.get_state()["tick"], before
        )

    def test_restart(self):
        self.connect_players()

        self.server.update()
        self.server.restart()

        state = self.server.get_state()

        self.assertEqual(
            state["players"]["1"]["score"], 0
        )

        self.assertEqual(
            state["players"]["2"]["score"], 0
        )

    def test_server_loop(self):
        self.connect_players()

        worker = threading.Thread(
            target=self.server.run,
            daemon=True
        )

        before = self.server.get_state()["tick"]

        worker.start()

        try:
            time.sleep(0.25)
        finally:
            self.server.stop()
            worker.join(timeout=2)

        after = self.server.get_state()["tick"]

        self.assertGreater(after, before)
        self.assertFalse(worker.is_alive())


class NetworkTests(unittest.TestCase):

    def test_message_encoding(self):
        message = {"type": "input", "right": True}

        encoded = encode_message(message)
        decoded = decode_message(encoded)

        self.assertEqual(message, decoded)

    def test_multiple_messages(self):
        buffer = MessageBuffer()

        first = {"type": "input"}
        second = {"type": "state"}

        data = (
            encode_message(first)
            + encode_message(second)
        )

        self.assertEqual(
            buffer.feed(data),
            [first, second]
        )

    def test_partial_message(self):
        buffer = MessageBuffer()

        message = {"type": "input", "up": True}
        encoded = encode_message(message)

        self.assertEqual(
            buffer.feed(encoded[:5]), []
        )

        self.assertEqual(
            buffer.feed(encoded[5:]), [message]
        )

    def test_state_serialization(self):
        server = GameServer()

        state = server.get_state()
        decoded = decode_message(
            encode_message(state)
        )

        self.assertEqual(state, decoded)


if __name__ == "__main__":
    unittest.main(verbosity=2)
