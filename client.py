import argparse
import logging
import math
import random
import socket

from protocol import MAX_MESSAGE, calculate_checksum, encode_message, recv_frame, send_frame


def introduce_error(message, probability):
    if not math.isfinite(probability) or not 0 <= probability <= 1:
        raise ValueError("Probability must be between 0 and 1")
    if message and random.random() < probability:
        error_position = random.randint(0, len(message) - 1)
        message = bytearray(message)
        message[error_position] ^= 0xFF
        logging.info("Error introduced at position %d.", error_position)
    return bytes(message)


def start_client(server_ip=None, port=8080):
    if server_ip is None:
        server_ip = input("Enter server IP (default: localhost): ").strip() or "127.0.0.1"
    with socket.create_connection((server_ip, port), timeout=10) as client_socket:
        while True:
            message = input("Enter message (or type 'quit' to exit): ").encode("utf-8")
            if message == b"quit":
                return
            if not message.strip() or len(message) > MAX_MESSAGE:
                logging.warning("Enter a nonempty message of at most %d bytes.", MAX_MESSAGE)
                continue
            try:
                probability = float(input("Enter error probability (0, 0.3, 0.5, 0.8, 1): "))
                transmitted = introduce_error(message, probability)
            except ValueError:
                logging.warning("Enter a numeric probability between 0 and 1.")
                continue
            send_frame(client_socket, encode_message(transmitted, calculate_checksum(message)))
            response = recv_frame(client_socket)
            if response is None:
                logging.info("Server closed the connection.")
                return
            logging.info("Server response: %s", response.decode("utf-8"))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    parser = argparse.ArgumentParser(description="TCP checksum demo client")
    parser.add_argument("--host", default=None)
    parser.add_argument("--port", type=int, default=8080)
    args = parser.parse_args()
    try:
        start_client(args.host, args.port)
    except (KeyboardInterrupt, EOFError):
        logging.info("Client stopped.")
    except (OSError, ValueError) as exc:
        parser.exit(1, f"Client error: {exc}\n")
