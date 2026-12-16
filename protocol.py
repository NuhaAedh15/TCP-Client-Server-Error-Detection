"""Shared application-layer framing and 16-bit checksum utilities."""
import struct

MAX_MESSAGE = 65536


def calculate_checksum(message):
    """Compute the 16-bit one's complement checksum of bytes."""
    checksum = 0
    for i in range(0, len(message), 2):
        word = (message[i] << 8) + (message[i + 1] if i + 1 < len(message) else 0)
        checksum += word
        checksum = (checksum & 0xffff) + (checksum >> 16)
    return ~checksum & 0xffff


def validate_checksum(message, received_checksum):
    return calculate_checksum(message) == received_checksum


def recv_exact(sock, size, allow_eof=False):
    data = bytearray()
    while len(data) < size:
        chunk = sock.recv(size - len(data))
        if not chunk:
            if allow_eof and not data:
                return None
            raise EOFError("Connection closed mid-frame")
        data.extend(chunk)
    return bytes(data)


def send_frame(sock, payload):
    if len(payload) > MAX_MESSAGE + 2:
        raise ValueError("Frame too large")
    sock.sendall(struct.pack("!I", len(payload)) + payload)


def recv_frame(sock):
    header = recv_exact(sock, 4, allow_eof=True)
    if header is None:
        return None
    size = struct.unpack("!I", header)[0]
    if size > MAX_MESSAGE + 2:
        raise ValueError("Frame too large")
    return recv_exact(sock, size)


def encode_message(message, checksum):
    if len(message) > MAX_MESSAGE:
        raise ValueError("Message exceeds 65536 bytes")
    return bytes(message) + struct.pack("!H", checksum)


def decode_message(frame):
    if len(frame) < 2:
        raise ValueError("Missing checksum")
    return frame[:-2], struct.unpack("!H", frame[-2:])[0]
