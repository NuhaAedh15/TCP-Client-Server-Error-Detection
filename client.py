import socket
import struct
import random
import logging

# Setting up logging
logging.basicConfig(level=logging.INFO)

def calculate_checksum(message):
    checksum = 0
    for i in range(0, len(message), 2):
        word = (message[i] << 8) + (message[i + 1] if i + 1 < len(message) else 0)
        checksum += word
        checksum = (checksum & 0xffff) + (checksum >> 16)
    return ~checksum & 0xffff

def introduce_error(message, probability):
    if random.random() < probability:
        error_position = random.randint(0, len(message) - 1)
        message = bytearray(message)
        message[error_position] ^= 0xFF
        logging.info(f"Error introduced at position {error_position}.")
    return message

def start_client():
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_ip = input("Enter server IP (default: localhost): ").strip() or "127.0.0.1"
    server_address = (server_ip, 8080)
    client_socket.connect(server_address)

    while True:
        message = input("Enter message (or type 'quit' to exit): ").encode()
        
        if message == b'quit':
            logging.info("Quitting the client.")
            break
        
        if not message.strip():
            logging.warning("Empty message is not allowed.")
            continue

        checksum = calculate_checksum(message)
        probability = float(input("Enter error probability (0.3, 0.5, 0.8): "))
        message_with_error = introduce_error(message, probability)

        client_socket.send(message_with_error + struct.pack('!H', checksum))
        
        response = client_socket.recv(1024)
        logging.info(f"Server response: {response.decode()}")

    client_socket.close()

if __name__ == "__main__":
    start_client()
