import sys
import socket
import threading

connected_users = {}
hashtag_subscribers = {}  
hashtag_messages = {}

def client_handler(client_conn, client_addr):
    try:
        user_name = client_conn.recv(1024).decode()
        if not user_name or user_name in [user[0] for user in connected_users.values()]:
            client_conn.send("Connection Failed: Username Taken".encode())
            client_conn.close()
            return
    except Exception as error:
        print(f"Error getting username: {error}", flush = True)
        client_conn.close()
        return

    connected_users[client_conn] = (user_name, set())
    client_conn.send(f"Connected to 127.0.0.1 on port {port_number}".encode())
    print(f"{user_name} logged in", flush = True)

    while True:
        try:
            data = client_conn.recv(1024).decode()
            if not data:
                print("Client has disconn", flush = True)
                break
            components = data.split(" ", 2)
            command_type = components[0]

            if command_type == "subscribe" and len(components) > 1:
                topic = components[1]
                if len(connected_users[client_conn][1]) < 5:
                    connected_users[client_conn][1].add(topic)
                    if topic not in hashtag_subscribers:
                        hashtag_subscribers[topic] = set()
                    else:
                        pass
                    hashtag_subscribers[topic].add(client_conn)
                    client_conn.send(f"subscribe: {topic} added".encode('utf-8'))
                    print(f'{user_name}: subscribed {topic}', flush = True)
                else:
                    client_conn.send("subscribe: Too many Subscriptions".encode())

            elif command_type == "unsubscribe" and len(components) > 1:
                topic = components[1]
                if topic in connected_users[client_conn][1]:
                    connected_users[client_conn][1].remove(topic)
                    hashtag_subscribers[topic].remove(client_conn)
                    if len(hashtag_subscribers[topic]) == 0:
                        del hashtag_subscribers[topic]
                    client_conn.send(f"unsubscribe: {topic} removed".encode())
                    print(f'{connected_users[client_conn][0]}: unsubscribed {topic}', flush = True)

            elif command_type == "message" and len(components) > 1:
                topic = components[1]
                message_text = components[2]
                if len(message_text) > 150 or len(message_text) < 1:
                    client_conn.send("Message: Illegal Message".encode('utf-8'))
                else:
                    print(f"{connected_users[client_conn][0]}: {topic} {message_text} sent", flush = True)
                    client_conn.send(f"{connected_users[client_conn][0]}: {topic} {message_text} sent".encode())
                    message_text = f"{connected_users[client_conn][0]}: {topic} {message_text}"                
                    if topic in hashtag_messages.keys():
                        hashtag_messages[topic].append(message_text)
                    else:
                        hashtag_messages[topic] = [message_text]
                    if topic in hashtag_subscribers:
                        for follower in hashtag_subscribers[topic]:
                            # print('follower', components[1], connected_users[client_conn][0])
                            if follower == connected_users[client_conn][0]:
                                follower.send(f"{connected_users[client_conn][0]}: {components[1]} {components[2]} sent".encode())
                            else:
                                follower.send(f"{connected_users[client_conn][0]}: {components[1]} {components[2]}".encode())
                    if "#ALL" in hashtag_subscribers:
                        for follower in hashtag_subscribers["#ALL"]:
                            if follower not in hashtag_subscribers.get(topic, set()):  # Avoid duplication
                                try:
                                    follower.send(message_text.encode())
                                except Exception as send_error:
                                    print(f"Error sending message to {connected_users[follower][0]}: {send_error}", flush=True)

            elif command_type == "timeline":
                timeline_data = []
                for topic in connected_users[client_conn][1]:
                    for message in hashtag_messages[topic]:
                    # print('connected_users[client_conn][1]', connected_users[client_conn][1])
                        timeline_data.append(message)
                if len(timeline_data) > 0:
                    maxx = len(timeline_data)
                    for entry in timeline_data[:maxx]:
                        client_conn.send(('timeline'+entry).encode())
                else:
                    client_conn.send("timeline: No Messages Available".encode())

            elif command_type == "exit":
                user_info = connected_users.pop(client_conn, None)
                if user_info:
                    user_name, topics = user_info
                    try:
                        print(f"{user_name} logged out", flush=True)
                    except BrokenPipeError:
                        print(f"Client {user_name} disconnected", flush=True)

                    for topic in topics:
                        if client_conn in hashtag_subscribers[topic]:
                            hashtag_subscribers[topic].remove(client_conn)
                        if not hashtag_subscribers[topic]:
                            del hashtag_subscribers[topic]
                    client_conn.send(f"{user_name} logged out".encode())
                break


        except Exception as error:
            print(f"Error with client {connected_users[client_conn][0]}: {error}", flush = True)
            break

    client_conn.close()

def initialize_server(port_number):
    server_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_sock.bind(('127.0.0.1', port_number))
    server_sock.listen(5)
    print(f"Server started on port {port_number}. Accepting connections", flush = True)
    while True:
        client_conn, client_addr = server_sock.accept()
        threading.Thread(target=client_handler, args=(client_conn, client_addr)).start()
        
if __name__ == "__main__":
    port_number = int(sys.argv[1])
    initialize_server(port_number)
