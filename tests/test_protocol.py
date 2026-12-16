import socket
import struct
import threading
import unittest

from client import introduce_error
from protocol import calculate_checksum, encode_message, recv_frame, send_frame, validate_checksum
from Server import handle_client


class ChecksumTests(unittest.TestCase):
    def test_known_values(self):
        self.assertEqual(calculate_checksum(b""), 0xffff)
        self.assertEqual(calculate_checksum(b"abc"), 0x3b9d)
        self.assertEqual(calculate_checksum(bytes.fromhex("0001f203f4f5f6f7")), 0x220d)

    def test_error_simulation(self):
        data = b"hello"
        self.assertEqual(introduce_error(data, 0), data)
        corrupted = introduce_error(data, 1)
        self.assertNotEqual(corrupted, data)
        self.assertFalse(validate_checksum(corrupted, calculate_checksum(data)))
        self.assertEqual(introduce_error(b"", 1), b"")

    def test_invalid_probability(self):
        for value in (-0.1, 1.1, float("nan"), float("inf")):
            with self.subTest(value=value), self.assertRaises(ValueError):
                introduce_error(b"abc", value)


class SocketTests(unittest.TestCase):
    def test_multiple_frames_and_corruption(self):
        client, server = socket.socketpair()
        errors = []
        def worker():
            try:
                with server:
                    server.settimeout(3)
                    handle_client(server)
            except Exception as exc:
                errors.append(exc)
        thread = threading.Thread(target=worker, daemon=True)
        thread.start()
        try:
            with client:
                client.settimeout(3)
                data = b"x" * 4096
                body = encode_message(data, calculate_checksum(data))
                wire = struct.pack("!I", len(body)) + body
                # Split a header and body; then send two frames together.
                client.sendall(wire[:2])
                client.sendall(wire[2:17])
                client.sendall(wire[17:])
                self.assertEqual(recv_frame(client), b"Message received correctly.")
                original = b"hello"
                corrupt = encode_message(introduce_error(original, 1), calculate_checksum(original))
                empty = encode_message(b"", calculate_checksum(b""))
                client.sendall(struct.pack("!I", len(corrupt)) + corrupt + struct.pack("!I", len(empty)) + empty)
                self.assertEqual(recv_frame(client), b"Error: Message corrupted.")
                self.assertEqual(recv_frame(client), b"Error: Empty message not allowed.")
                send_frame(client, b"x")
                self.assertEqual(recv_frame(client), b"Error: Invalid message frame.")
                data = "Hello 🌍".encode()
                send_frame(client, encode_message(data, calculate_checksum(data)))
                self.assertEqual(recv_frame(client), b"Message received correctly.")
        finally:
            thread.join(4)
        self.assertFalse(thread.is_alive())
        self.assertFalse(errors)

    def test_truncated_frame(self):
        left, right = socket.socketpair()
        with left, right:
            left.sendall(struct.pack("!I", 5) + b"ab")
            left.shutdown(socket.SHUT_WR)
            with self.assertRaises(EOFError):
                recv_frame(right)

    def test_oversized_frame(self):
        left, right = socket.socketpair()
        with left, right:
            left.sendall(struct.pack("!I", 65539))
            with self.assertRaises(ValueError):
                recv_frame(right)


if __name__ == "__main__":
    unittest.main()
