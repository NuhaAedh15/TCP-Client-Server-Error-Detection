import argparse
import logging
import socket

from protocol import calculate_checksum, validate_checksum, decode_message, recv_frame, send_frame


def handle_client(client_socket):
    while True:
        frame = recv_frame(client_socket)
        if frame is None:
            return
        try:
            message, received_checksum = decode_message(frame)
        except ValueError:
            send_frame(client_socket, b"Error: Invalid message frame.")
            continue
        if not validate_checksum(message, received_checksum):
            logging.warning("Checksum mismatch.")
            send_frame(client_socket, b"Error: Message corrupted.")
        elif not message.strip():
            send_frame(client_socket, b"Error: Empty message not allowed.")
        else:
            try:
                message.decode("utf-8")
            except UnicodeDecodeError:
                send_frame(client_socket, b"Error: Invalid UTF-8 message.")
                continue
            logging.info("Valid message received (%d bytes).", len(message))
            send_frame(client_socket, b"Message received correctly.")


def start_server(host="127.0.0.1", port=8080):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_socket:
        server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server_socket.bind((host, port))
        server_socket.listen(1)
        logging.info("Server listening on %s:%d", host, server_socket.getsockname()[1])
        while True:
            client_socket, addr = server_socket.accept()
            with client_socket:
                logging.info("Connection established with %s", addr)
                client_socket.settimeout(300)
                try:
                    handle_client(client_socket)
                except (OSError, EOFError, ValueError) as exc:
                    logging.warning("Connection ended: %s", exc)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    parser = argparse.ArgumentParser(description="TCP checksum demo server")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8080)
    args = parser.parse_args()
    try:
        start_server(args.host, args.port)
    except KeyboardInterrupt:
        logging.info("Server stopped.")
    except OSError as exc:
        parser.exit(1, f"Server error: {exc}\n")
