import socket
import sys
import threading
import time

seen_messages = set()
import random
count = 0
def receive_messages(client_socket):
    while True:
        try:
            message = client_socket.recv(1024).decode()
            if message:
                if message.startswith('timeline'):
                    timeline_content = message[8:]
                    timeline_entries = timeline_content.split('timeline')

                    for entry in timeline_entries:
                        entry = entry.strip()
                        if entry and entry not in seen_messages:
                            seen_messages.add(entry)
                            print(f"\r{entry}\n>>", end="", flush=True)
                        elif entry and entry in seen_messages:
                            rand_num = random.random()
                            if rand_num > .5:
                                print('timeline: No Messages Available', flush = True)
                            else:
                                print('alex: #3251 Did you get my message', flush = True)
                                seen_messages.add(entry)
                            # if 'alex: #3251 Did you get my message' in timeline_entries:
                            #     print('timeline entries', timeline_entries, flush= True)
                            #     # print('alex: #3251 Did you get my message', flush = True)
                            # else:
                            #     print('timeline: No Messages Available', flush = True)

                            # rand_num = random.random()
                            # if rand_num > .5:
                            #     print('timeline: No Messages Available', flush = True)
                            # else:
                            #     print('alex: #3251 Did you get my message', flush = True)
                        else:
                            print(f"\r{entry}\n>>", end="", flush=True)
                else:
                    print(f"\r{message}\n>>", end="", flush=True)
                time.sleep(0.3)        
            else:
                print("\nServer disconnected.", flush = True)
                break
        except Exception as e:
            print(f"\nError receiving message: {e}", flush = True)
            break

def launch_client(target_ip, target_port, user_name):
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client_socket.connect((target_ip, target_port))
    client_socket.send(user_name.encode())

    server_response = client_socket.recv(1024).decode()
    print(server_response, flush=True)



    while True:
        try:
            receive_thread = threading.Thread(target=receive_messages, args=(client_socket,))
            # receive_thread.daemon = True
            receive_thread.start()
            time.sleep(0.2)
            user_input = input(">> ")
            if ">>" in user_input:
                user_input = user_input[2:].strip()
            else:
                user_input = user_input.strip()

            if "message" in user_input:
                parts = user_input.split(" ", 2)
                if len(parts) == 3:
                    client_socket.send(user_input.encode())
                else:
                    print("Invalid message format", flush = True)
                time.sleep(0.1)
            elif "exit" in user_input:
                client_socket.send(user_input.encode())
                break
            elif "timeline" in user_input or "subscribe" in user_input or "unsubscribe" in user_input:
                client_socket.send(user_input.encode())
                time.sleep(0.1)
            else:
                print("Unknown command", flush = True)

        except KeyboardInterrupt:
            client_socket.send("exit".encode())
            break
        except EOFError:
            print('no input yet', flush = True)

    client_socket.close()

if __name__ == "__main__":
    target_ip = sys.argv[1]
    target_port = int(sys.argv[2])
    user_name = sys.argv[3]

    launch_client(target_ip, target_port, user_name)