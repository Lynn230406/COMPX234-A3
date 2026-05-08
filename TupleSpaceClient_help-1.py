import socket
import sys
import os


def receive_n(sock, num_bytes):
    data = b""
    while len(data) < num_bytes:
        chunk = sock.recv(num_bytes - len(data))
        if not chunk:
            break
    return data


def main():
    if len(sys.argv) != 4:
        print("Usage: python tuple_space_client.py <server-hostname> <server-port> <input-file>")
        sys.exit(1)

    hostname = sys.argv[1]
    port = int(sys.argv[2])
    input_file_path = sys.argv[3]

    with open(input_file_path, 'r') as file:
        lines = file.readlines()

    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect((hostname, port))

    for line in lines:
        line = line.strip()
        if not line:
            continue

        parts = line.split(" ", 1)
        cmd = parts[0].upper()

        if cmd == "PUT":
            cmd = "P"
        elif cmd == "GET":
            cmd = "G"
        elif cmd == "READ":
            cmd = "R"

        if cmd not in ("P", "G", "R"):
            print(f"{line}: ERR unknown command")
            continue

        key = ""
        val = ""
        msg = ""

        if cmd in ("R", "G"):
            if len(parts) < 2:
                print(f"{line}: ERR missing key")
                continue
            key = parts[1]
            if len(key) > 999:
                print(f"{line}: ERR key too long")
                continue
            msg = f"{6 + len(key):03d} {cmd} {key}"

        elif cmd == "P":
            if len(parts) < 2:
                print(f"{line}: ERR missing key and value")
                continue
            rest = parts[1]
            kv_parts = rest.split(" ", 1)
            if len(kv_parts) < 2:
                print(f"{line}: ERR missing value")
                continue
            key = kv_parts[0]
            val = kv_parts[1]

            if len(key) > 999 or len(val) > 999:
                print(f"{line}: ERR key/value too long")
                continue
            if len(key) + 1 + len(val) > 970:
                print(f"{line}: ERR key/value combined too long")
                continue

            msg = f"{7 + len(key) + len(val):03d} P {key} {val}"

        sock.sendall(msg.encode())
        resp_hdr = receive_n(sock, 3)
        resp_len = int(resp_hdr.decode())
        resp_body = receive_n(sock, resp_len - 3)
        print(f"{line}: {resp_body.decode().strip()}")

    sock.close()


if __name__ == "__main__":
    main()
