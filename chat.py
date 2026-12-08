import socket      # network communication
import sys         # read what you type after "chat.py"
import threading   # do two things at once

PORT = 5050


def receive(connection, disconnected):
    try:
        for line in connection.makefile("r", encoding="utf-8"):
            print(">> ", line.rstrip())
    except OSError:
        pass
    disconnected.set()
    print("Connection closed. Press Enter to exit.")


def chat(connection):
    print("Connected! Type /quit to leave.")
    disconnected = threading.Event()
    thread = threading.Thread(target=receive, args=(connection, disconnected), daemon=True)
    thread.start()

    while True:
        message = input()
        if message == "/quit" or disconnected.is_set():
            break
        connection.sendall((message + "\n").encode("utf-8"))


def host():
    with socket.create_server(("", PORT)) as server:
        print("Waiting for your friend...")
        connection, address = server.accept()
    print(address[0], "connected")
    return connection


if len(sys.argv) == 2 and sys.argv[1] == "host":
    connection = host()
elif len(sys.argv) == 3 and sys.argv[1] == "join":
    connection = socket.create_connection((sys.argv[2], PORT))
else:
    sys.exit("Usage: chat.py host  |  chat.py join IP")

with connection:
    chat(connection)
