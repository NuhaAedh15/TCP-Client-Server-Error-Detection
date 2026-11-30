
# TCP Client-Server Error Detection

## Project Overview

A Python-based network programming application that demonstrates TCP client-server communication, message integrity verification, and simulated data corruption using a 16-bit one's complement checksum.

Originally developed as a Computer Networks academic team project at Imam Muhammad ibn Saud Islamic University (IMSIU).

## Features

- TCP socket-based client-server communication.
- 16-bit one's complement checksum calculation.
- Random data corruption simulation with probabilities of 30%, 50%, and 80%.
- Server-side checksum validation.
- Corrupted message detection and error responses.
- Empty message validation.
- Configurable server IP address.
- Graceful connection termination.

## Technologies Used

- Python 3
- TCP/IP
- Socket Programming
- Struct
- Logging
- Virtual Machines

## How It Works

1. The client establishes a TCP connection with the server.
2. The client calculates a checksum for the original message.
3. Random errors may be introduced into the message.
4. The message and original checksum are transmitted to the server.
5. The server recalculates and compares the checksum.
6. The server returns a success or error response.

## How to Run

Start the server:

`python3 Server.py`

Open another terminal and start the client:

`python3 client.py`

Press Enter to use localhost, or provide the server's IP address for communication between different machines.

Enter a message and select an error probability.

Type `quit` to terminate the connection.

## Project Structure

- `client.py` — Client communication, checksum calculation, and error simulation.
- `Server.py` — Server communication, checksum validation, and response handling.

## Skills Demonstrated

- Network programming
- Client-server architecture
- Data integrity and error detection
- Binary operations
- Network troubleshooting
- Python development

## Limitations

This is an educational, single-client prototype. Future improvements include TCP message framing, stronger input validation, automated testing, and multiple-client support.

## Contributors

- Nuha Aedh Alrubayyi
- Seetah Aldawas
- Latifah Almugarry

## Academic Context

Computer Networks — CS330

Imam Muhammad ibn Saud Islamic University (IMSIU)
