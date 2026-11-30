import socket
import struct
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

def validate_checksum(message, received_checksum):
    calculated_checksum = calculate_checksum(message)
    return calculated_checksum == received_checksum

def start_server():
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.bind(('0.0.0.0', 8080))  # Listen on all interfaces
    server_socket.listen(1)
    
    logging.info("Server is listening on port 8080...")
    client_socket, addr = server_socket.accept()
    logging.info(f"Connection established with {addr}")
    
    while True:
        try:
            data = client_socket.recv(1024)
            if not data:
                break

            message = data[:-2]
            received_checksum = struct.unpack('!H', data[-2:])[0]
            
            if len(message.strip()) == 0:
                logging.warning("Received an empty message.")
                client_socket.send(b"Error: Empty message not allowed.")
                continue

            if validate_checksum(message, received_checksum):
                logging.info(f"Valid message received: {message.decode()}")
                client_socket.send(b"Message received correctly.")
            else:
                logging.error("Checksum mismatch. Sending error response.")
                client_socket.send(b"Error: Message corrupted.")
        
        except Exception as e:
            logging.error(f"Error: {e}")
            break
    
    client_socket.close()
    server_socket.close()

if __name__ == "__main__":
    start_server()
