# TCP Client-Server Error Detection

A Python networking project demonstrating TCP socket communication, application-layer integrity verification, and simulated byte corruption using a 16-bit one's complement checksum.

Originally developed as a Computer Networks academic team project at Imam Muhammad ibn Saud Islamic University (IMSIU).

## Features

- TCP client/server communication with length-prefixed message framing.
- Shared 16-bit one's complement checksum implementation.
- Simulated byte corruption at configurable probabilities (including 0%, 30%, 50%, 80%, and 100%).
- Server-side validation, clear error responses, UTF-8 support and input limits.
- Configurable server address and port; sequential client connections.
- Standard-library regression tests for checksum calculations, framing and corruption detection.

## Architecture

```mermaid
flowchart LR
    A[Client message] --> B[Calculate checksum]
    B --> C[Simulate corruption]
    C --> D[Send framed message and original checksum]
    D --> E[Server reads complete frame]
    E --> F{Checksum matches?}
    F -->|Yes| G[Validate message and acknowledge]
    F -->|No| H[Corruption response]
```

The simulation changes a payload byte **before** it is sent over TCP, while preserving the original application checksum. This demonstrates application-level error detection; it does not disable or replace TCP's built-in reliability and checksum mechanisms.

## Getting started

Requires Python 3; no external packages are needed.

```bash
git clone https://github.com/NuhaAedh15/TCP-Client-Server-Error-Detection.git
cd TCP-Client-Server-Error-Detection
python3 Server.py
```

In a second terminal:

```bash
python3 client.py
```

Press Enter for localhost. Enter a message, then choose an error probability. Type `quit` to disconnect and Ctrl+C in the server terminal to stop it.

For a predictable demonstration:

| Input | Probability | Expected server response |
|---|---:|---|
| Hello | 0 | Message received correctly. |
| Hello | 1 | Error: Message corrupted. |

Intermediate probabilities are random per message; they do not represent the percentage of bytes changed.

For two machines on a trusted local network, run `python3 Server.py --host 0.0.0.0` on the server, then `python3 client.py --host SERVER_IP` on the client, replacing SERVER_IP with the actual IP address. Both use port 8080 by default; change it with `--port` on both sides if needed. The default server binds only to localhost.

## Protocol

Requests use a four-byte unsigned big-endian length, followed by the UTF-8 payload and a two-byte big-endian checksum. Responses use a four-byte length followed by response text. The length counts the frame body only. Messages are limited to 65,536 bytes. The updated protocol requires the updated client and server together.

## Project structure

```text
TCP-Client-Server-Error-Detection/
├── client.py
├── Server.py
├── protocol.py
├── tests/
│   └── test_protocol.py
├── .github/workflows/tests.yml
├── .gitignore
└── README.md
```

## Testing

```bash
python3 -m unittest discover -s tests -v
```

Tests cover known checksum values, corruption, invalid probabilities, fragmented and combined frames, long and Unicode messages, incomplete frames, and size limits.

## Technologies and skills

Python, TCP/IP, socket programming, binary serialization, checksums, client-server architecture, networking troubleshooting and automated testing.

## Limitations

This educational prototype handles one active client at a time. The application checksum is not cryptographic authentication and cannot detect every possible corruption pattern. The protocol has no encryption or authentication; use it locally or on a trusted test network rather than exposing it to the public internet.

## Contributors

- Nuha Aedh Alrubayyi
- Seetah Aldawas
- Latifah Almugarry

## Academic context

Computer Networks — CS330, Imam Muhammad ibn Saud Islamic University (IMSIU).

The original coursework has received maintenance improvements to framing, validation, documentation and testing.
