import socket
import pickle

class Network:
    def __init__(self, server_ip="127.0.0.1", port=5555):
        self.client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server = server_ip
        self.port = port
        self.addr = (self.server, self.port)
        
        # When the Network is created, it automatically tries to connect
        self.player_id = self.connect()

    def connect(self):
        try:
            self.client.connect(self.addr)
            # Waits to receive an initial message from the server (e.g., "You are Player 1")
            return pickle.loads(self.client.recv(4096))
        except Exception as e:
            print(f"Connection error: {e}")
            return None

    def send(self, data):
        """
        Sends data to the server and returns the server's response.
        data: any Python object (string, list, dict, etc.)
        """
        try:
            # pickle.dumps() converts the Python object into a byte stream
            self.client.send(pickle.dumps(data))
            
            # pickle.loads() converts the received byte stream back into a Python object
            return pickle.loads(self.client.recv(4096))
        except socket.error as e:
            print(f"Network error: {e}")
            return None