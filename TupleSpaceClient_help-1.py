import socket
import sys
import os

def receive_n(sock, num_bytes):
    """Read exactly num_bytes from the socket."""
    data = b""
    while len(data) < num_bytes:
        chunk = sock.recv(num_bytes - len(data))
        if not chunk:  # 连接断开或出错
            break
        data += chunk
    return data

def main():
    if len(sys.argv) != 4:
        print("Usage: python tuple_space_client.py <server-hostname> <server-port> <input-file>")
        sys.exit(1)

    hostname = sys.argv[1]
    port = int(sys.argv[2])
    input_file_path = sys.argv[3]

    if not os.path.exists(input_file_path):
        print(f"Error: Input file '{input_file_path}' does not exist.")
        sys.exit(1)

    with open(input_file_path, 'r') as file:
        lines = file.readlines()

    # TASK 1: Create a TCP/IP socket and connect it to the server.
    # Hint: socket.socket(socket.AF_INET, socket.SOCK_STREAM) creates the socket.
    # Then call sock.connect((hostname, port)) to connect.


    try:

        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.connect((hostname, port))
        for line in lines:
            line = line.strip()
            if not line:
                continue

            parts = line.split(" ", 2)
            cmd = parts[0]
            message = ""

            # TASK 2: Build the protocol message string to send to the server.
            # Format:  "NNN X key"        for READ / GET
            #          "NNN P key value"   for PUT
            # where NNN is the total message length as a zero-padded 3-digit number,
            # X is "R" for READ and "G" for GET.
            # Hint: for READ/GET, size = 6 + len(key). For PUT, size = 7 + len(key) + len(value).
            # Reject lines with invalid format or key+" "+value > 970 chars.

            key = ""
            value = ""
            valid = True

            if cmd == "R" or cmd == "G":
                if len(parts) != 2:
                    valid = False
                else:
                    key = parts[1]
                    total_len = 6 + len(key)
                    message = f"{total_len:03d} {cmd} {key}"
            elif cmd == "P":
                if len(parts) != 3:
                    valid = False
                else:
                    key = parts[1]
                    value = parts[2]
                    if len(key) + len(value) + 1 > 970:
                        valid = False
                    else:
                        total_len = 7 + len(key) + len(value)
                        message = f"{total_len:03d} P {key} {value}"
            else:
                valid = False

            if not valid:
                print(f"{line}: Invalid command")
                continue


            # TASK 3: Send the message to the server, then receive the response.
            # - Send:    sock.sendall(message.encode())
            # - Receive: first read 3 bytes to get the response size (like the server does).
            #            Then read the remaining (size - 3) bytes to get the response body.

            sock.sendall(message.encode())

            resp_size_data = receive_n(sock, 3)
            resp_size = int(resp_size_data.decode())

            response_buffer = receive_n(sock, resp_size - 3)


            response = response_buffer.decode().strip()
            print(f"{line}: {response}")

    except (socket.error, ValueError) as e:
        print(f"Error: {e}")
        sys.exit(1)
    finally:
        # TASK 4: Close the socket when done (already called for you — explain why
        # finally: is the right place to do this even if an error occurs above).

        # TASK 4 explanation:
        # The finally block always executes regardless of try errors,
        # so the socket is ALWAYS closed safely to avoid resource leaks.
        sock.close()


if __name__ == "__main__":
    main()