
import json


def encode_message(message):
    if not isinstance(message, dict):
        raise TypeError("Message must be a dictionary.")

    return (
        json.dumps(message, allow_nan=False) + "\n"
    ).encode("utf-8")


def decode_message(data):
    message = json.loads(data.decode("utf-8"))

    if not isinstance(message, dict):
        raise ValueError("Invalid message format.")

    return message


class MessageBuffer: #need one to ensure data returns exactly 1 whole message
    def __init__(self):
        self.buffer = b""

    def feed(self, data):
        self.buffer += data
        messages = []

        while b"\n" in self.buffer:
            line, self.buffer = self.buffer.split(
                b"\n", 1
            )

            if line.strip():
                messages.append(decode_message(line))

        return messages
