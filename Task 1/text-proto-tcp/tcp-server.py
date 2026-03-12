import socket
import threading

HOST = "127.0.0.1"
PORT = 3333
BUFFER_SIZE = 1024

class State:
    def __init__(self):
        self.data = {}
        self.lock = threading.Lock()

    def add(self, key, value):
        with self.lock:
            self.data[key] = value
        return "OK, am adaugat elementul"

    def get(self, key):
        with self.lock:
            if key in self.data:
                return f"DATA {self.data[key]}"
            return "Oh, no! ERROR invalid key"

    def remove(self, key):
        with self.lock:
            if key in self.data:
                value = self.data[key]
                del self.data[key]
                return f"OK, am sters elementul: {value}"
            return "Oh, no! ERROR invalid key"

    def list_items(self):
        with self.lock:
            values = ",".join(f"{k}={v}" for k, v in self.data.items())
            return f"DATA|{values}"

    def count(self):
        with self.lock:
            return f"DATA {len(self.data)}"

    def clear(self):
        with self.lock:
            self.data.clear()
            return ":P all data deleted..."

    def update(self, key, value):
        with self.lock:
            if key not in self.data:
                return "Oh, no! ERROR invalid key"
            self.data[key] = value
            return "Hooray!! Data updated"

    def pop(self, key):
        with self.lock:
            if key in self.data:
                value = self.data.pop(key)
                return f"DATA {value}"
            return "Oh, no! ERROR invalid key"

state = State()

def process_command(command):
    parts = command.split(maxsplit=2)
    if not parts:
        return "Oh...ERROR invalid command", False

    cmd = parts[0].upper()

    if cmd == "ADD":
        if len(parts) < 3:
            return "Oh...ERROR invalid command", False
        key, value = parts[1], parts[2]
        return state.add(key, value), False

    if cmd == "GET":
        if len(parts) != 2:
            return "Oh...ERROR invalid command", False
        return state.get(parts[1]), False

    if cmd == "REMOVE":
        if len(parts) != 2:
            return "Oh...ERROR invalid command", False
        return state.remove(parts[1]), False

    if cmd == "LIST":
        if len(parts) != 1:
            return "Oh...ERROR invalid command", False
        return state.list_items(), False

    if cmd == "COUNT":
        if len(parts) != 1:
            return "Oh...ERROR invalid command", False
        return state.count(), False

    if cmd == "CLEAR":
        if len(parts) != 1:
            return "Oh...ERROR invalid command", False
        return state.clear(), False

    if cmd == "UPDATE":
        if len(parts) < 3:
            return "Oh...ERROR invalid command", False
        key, value = parts[1], parts[2]
        return state.update(key, value), False

    if cmd == "POP":
        if len(parts) != 2:
            return "Oh...ERROR invalid command", False
        return state.pop(parts[1]), False

    if cmd == "QUIT":
        return "Mi-a facut placere! Bye, bye", True

    return "Oh...ERROR unknown command", False

def handle_client(client_socket):
    with client_socket:
        while True:
            try:
                data = client_socket.recv(BUFFER_SIZE)
                if not data:
                    break

                command = data.decode('utf-8').strip()
                response, should_close = process_command(command)
                
                response_data = f"{len(response)} {response}".encode('utf-8')
                client_socket.sendall(response_data)

                if should_close:
                    break

            except Exception as e:
                error_message = f"Oh...ERROR {str(e)}"
                response_data = f"{len(error_message)} {error_message}".encode('utf-8')
                client_socket.sendall(response_data)
                break

def start_server():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_socket:
        server_socket.bind((HOST, PORT))
        server_socket.listen()
        print(f"[SERVER] Listening on {HOST}:{PORT}")

        while True:
            client_socket, addr = server_socket.accept()
            print(f"[SERVER] Connection from {addr}")
            threading.Thread(target=handle_client, args=(client_socket,), daemon=True).start()

if __name__ == "__main__":
    start_server()
