import hashlib
import socket
import sys
import threading

from nacl.exceptions import CryptoError
from nacl.public import Box, PrivateKey, PublicKey

PORT = 5050             # chat (TCP)
DISCOVERY_PORT = 5051   # finding the host (UDP)


def answer_searches(udp):
    # reply "I'm here" to anyone looking for a chat
    while True:
        data, address = udp.recvfrom(1024)
        if data == b"CHAT?":
            udp.sendto(b"CHAT!", address)


def host():
    with socket.create_server(("", PORT)) as server:
        udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        udp.bind(("", DISCOVERY_PORT))
        threading.Thread(target=answer_searches, args=(udp,), daemon=True).start()
        print("Waiting for your friend...")
        connection, address = server.accept()
    print(address[0], "connected")
    return connection


def find_host():
    udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    udp.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
    udp.settimeout(5)
    print("Looking for a chat on your network...")
    try:
        # shout to everyone on the local network
        udp.sendto(b"CHAT?", ("255.255.255.255", DISCOVERY_PORT))
        data, address = udp.recvfrom(1024)
    except OSError:
        sys.exit("No chat found. Try: chat.py join IP")
    finally:
        udp.close()
    return address[0]


def secure(connection, reader):
    # swap public keys, the private key never leaves this computer
    private_key = PrivateKey.generate()
    my_key = bytes(private_key.public_key)
    connection.sendall(my_key.hex().encode() + b"\n")
    friend_key = bytes.fromhex(reader.readline().decode().strip())

    # both people must see the same code
    code = hashlib.sha256(b"".join(sorted([my_key, friend_key]))).hexdigest()[:20]
    print("Safety code:", " ".join(code[i:i + 4] for i in range(0, 20, 4)))
    print("Compare it with your friend by phone or in person.")
    if input("Is it the same? (yes/no): ").strip().lower() != "yes":
        sys.exit("Chat cancelled.")

    return Box(private_key, PublicKey(friend_key))


def receive(reader, box, disconnected):
    try:
        for line in reader:
            message = box.decrypt(bytes.fromhex(line.decode().strip()))
            print("Friend:", message.decode("utf-8"))
    except (OSError, ValueError, CryptoError):
        pass
    disconnected.set()
    print("Connection closed. Press Enter to exit.")


def chat(connection):
    reader = connection.makefile("rb")
    box = secure(connection, reader)
    print("Encrypted chat ready! Type /quit to leave.")

    disconnected = threading.Event()
    threading.Thread(target=receive, args=(reader, box, disconnected), daemon=True).start()

    while True:
        message = input()
        if message == "/quit" or disconnected.is_set():
            break
        encrypted = box.encrypt(message.encode("utf-8"))
        connection.sendall(encrypted.hex().encode() + b"\n")


if sys.argv[1:] == ["host"]:
    connection = host()
elif sys.argv[1:] == ["join"]:
    connection = socket.create_connection((find_host(), PORT))
elif len(sys.argv) == 3 and sys.argv[1] == "join":
    connection = socket.create_connection((sys.argv[2], PORT))
else:
    sys.exit("Usage: chat.py host  |  chat.py join [IP]")

with connection:
    chat(connection)
