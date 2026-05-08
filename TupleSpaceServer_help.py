import socket
import sys
import threading
import time

tuple_space = {}
total_clients = 0
total_operations = 0
read_count = 0
get_count = 0
put_count = 0
error_count = 0
lock = threading.Lock()

def receive_n(sock, num_bytes):
    data = b""
    while len(data) < num_bytes:
        chunk = sock.recv(num_bytes - len(data))
        if not chunk:
            break
        data += chunk
    return data

def increment_stat(stat_name):
    global total_clients, total_operations, read_count, get_count, put_count, error_count
    with lock:
        if stat_name == "total_clients":
            total_clients += 1
        elif stat_name == "total_operations":
            total_operations += 1
        elif stat_name == "read_count":
            read_count += 1
        elif stat_name == "get_count":
            get_count += 1
        elif stat_name == "put_count":
            put_count += 1
        elif stat_name == "error_count":
            error_count += 1

def print_stats():
    while True:
        time.sleep(10)
        with lock:
            tuple_count = len(tuple_space)
            avg_key_size = avg_value_size = avg_tuple_size = 0
            if tuple_count > 0:
                total_key_size = sum(len(k) for k in tuple_space.keys())
                total_value_size = sum(len(v) for v in tuple_space.values())
                avg_key_size = total_key_size / tuple_count
                avg_value_size = total_value_size / tuple_count
                avg_tuple_size = avg_key_size + avg_value_size
            print("\n--- Tuple Space Stats ---")
            print(f"Tuples: {tuple_count}")
            print(f"Avg Tuple Size: {avg_tuple_size:.2f}")
            print(f"Avg Key Size: {avg_key_size:.2f}")
            print(f"Avg Value Size: {avg_value_size:.2f}")
            print(f"Clients: {total_clients}")
            print(f"Operations: {total_operations}")
            print(f"READs: {read_count}")
            print(f"GETs: {get_count}")
            print(f"PUTs: {put_count}")
            print(f"Errors: {error_count}\n")

def handle_client(client_socket):
    increment_stat("total_clients")
    try:
        while True:
            size_buf = receive_n(client_socket, 3)
            if not size_buf:
                break
            msg_size = int(size_buf.decode())
            message_buffer = receive_n(client_socket, msg_size - 3)
            message_buffer = message_buffer.decode().strip()
            response = handle_request(message_buffer)
            full_response = f"{len(response) + 4:03d} {response}"
            client_socket.sendall(full_response.encode())
    except:
        pass
    finally:
        client_socket.close()
def handle_request(message):
    global tuple_space
    increment_stat("total_operations")
    if len(message) < 3:
        increment_stat("error_count")
        return "ERR Invalid message"

    parts = message.split(" ", 1)
    if len(parts) < 2:
        increment_stat("error_count")
        return "ERR Invalid message"

    op = parts[0]
    rest = parts[1]

    if op in ("R", "G"):
        key = rest
        val = ""
    elif op == "P":
        kv_parts = rest.split(" ", 1)
        if len(kv_parts) < 2:
            increment_stat("error_count")
            return "ERR Invalid PUT"
        key = kv_parts[0]
        val = kv_parts[1]
    else:
        increment_stat("error_count")
        return "ERR Unknown operation"

    if len(key) > 999:
        increment_stat("error_count")
        return "ERR Key too long"

    with lock:
        if op == "R":
            increment_stat("read_count")
            if key in tuple_space:
                return f"OK ({key}, {tuple_space[key]}) read"
            else:
                increment_stat("error_count")
                return f"ERR {key} does not exist"

        elif op == "G":
            increment_stat("get_count")
            val = tuple_space.pop(key, None)
            if val is not None:
                return f"OK ({key}, {val}) removed"
            else:
                increment_stat("error_count")
                return f"ERR {key} does not exist"

        elif op == "P":
            if key in tuple_space:
                increment_stat("error_count")
                return f"ERR {key} already exists"
            if len(val) > 999 or (len(key) + 1 + len(val)) > 970:
                increment_stat("error_count")
                return "ERR Too long"
            tuple_space[key] = val
            return f"OK ({key}, {val}) added"

def main():
    if len(sys.argv) != 2:
        print("Usage: python TupleSpaceServer.py <port>")
        sys.exit(1)
    port = int(sys.argv[1])
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.bind(("", port))
    server_socket.listen(5)
    print(f"Server started on port {port}")
    threading.Thread(target=print_stats, daemon=True).start()
    try:
        while True:
            client_sock, addr = server_socket.accept()
            threading.Thread(target=handle_client, args=(client_sock,)).start()
    except KeyboardInterrupt:
        server_socket.close()

if __name__ == "__main__":
    main()
