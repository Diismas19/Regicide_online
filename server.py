import socket
import threading
import pickle
from game import Game

# Listening on 0.0.0.0 allows connections from Hamachi, Wi-Fi, etc.
SERVER_IP = "0.0.0.0" 
PORT = 5555

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
try:
    s.bind((SERVER_IP, PORT))
except socket.error as e:
    print(f"Error binding socket: {e}")

s.listen(4)
print("==================================================")
print("SERVER STARTED!")
print(f"Listening for connections on port {PORT}...")
print("==================================================")

connected_players = []
game_instance = None
global_id_counter = 0

game_over = False
game_over_message = ""

def get_game_state_for_player(display_name):
    """Builds a secure state dictionary for a specific player."""
    if not game_instance:
        return {"status": "LOBBY", "players_connected": connected_players}
        
    if game_over:
        return {"status": "GAME_OVER", "message": game_over_message}

    hand_sizes = {p: len(game_instance.hands[p]) for p in game_instance.players}

    return {
        "status": "IN_PROGRESS",
        "current_enemy": game_instance.current_enemy,
        "enemy_damage": game_instance.enemy_current_damage,
        "enemy_shield": game_instance.enemy_spades_shield,
        "table_cards": game_instance.table_cards,
        "my_hand": game_instance.hands.get(display_name, []),
        "current_turn": game_instance.get_current_player(),
        "current_phase": game_instance.current_phase,
        "damage_to_take": game_instance.damage_to_take,
        "discard_size": len(game_instance.discard_pile),
        "tavern_size": len(game_instance.tavern_deck),
        "hand_sizes": hand_sizes,
        "max_hand_size": game_instance.max_hand_size,
        "solo_jesters": game_instance.solo_jesters,
        "message_log": game_instance.message_log[-5:] 
    }

def threaded_client(conn, player_id):
    global game_instance, game_over, game_over_message
    
    internal_id = f"Player_{player_id}"
    display_name = internal_id
    is_host = (player_id == 1)
    
    conn.send(pickle.dumps({"id": internal_id, "is_host": is_host}))
    
    while True:
        try:
            data = pickle.loads(conn.recv(4096))
            if not data:
                break
            
            if isinstance(data, dict):
                command = data.get("command")
                payload = data
            else:
                command = data
                payload = {}

            if command == "GET_STATE":
                pass 
                
            elif command == "SET_NAME":
                new_name = payload.get("name", "").strip()
                if new_name:
                    # Prevent duplicate names breaking the game logic
                    if new_name in connected_players and new_name != display_name:
                        new_name = f"{new_name}_{player_id}"
                        
                    # Replace the old name with the new one in the lobby list
                    if display_name in connected_players:
                        idx = connected_players.index(display_name)
                        connected_players[idx] = new_name
                        
                    print(f"[{internal_id}] changed name to '{new_name}'")
                    display_name = new_name
            
            elif command == "START_GAME":
                if is_host and not game_instance:
                    print(f"\n>>> {display_name} (Host) started the game! <<<")
                    game_instance = Game(connected_players)
                    game_instance.start_game()

            elif command == "USE_JESTER":
                if game_instance and game_instance.get_current_player() == display_name:
                    game_instance.use_solo_jester(display_name)
                    
            elif command == "PLAY_TURN":
                if game_instance and game_instance.get_current_player() == display_name:
                    cards = payload.get("cards", [])

                    if not game_instance.is_valid_play(cards):
                        print(f"BLOCKED: {display_name} attempted an illegal play: {cards}")

                        import pickle
                        conn.sendall(pickle.dumps(game_instance.get_state(display_name)))
                        
                        continue

                    print(f"\n{display_name} played: {cards}")
                    
                    game_instance.process_turn(display_name, cards)
                    
                    if game_instance.current_enemy is None:
                        game_over = True
                        game_over_message = "VICTORY! All monarchs defeated!"
                        print(game_over_message)
                        
            elif command == "DISCARD":
                if game_instance and game_instance.get_current_player() == display_name:
                    cards = payload.get("cards", [])
                    print(f"\n{display_name} discarded to survive: {cards}")
                    
                    survived = game_instance.process_discard_for_damage(display_name, cards)
                    
                    if survived:
                        game_instance.next_turn()
                    else:
                        game_over = True
                        game_over_message = f"GAME OVER! {display_name} was defeated by the royal."
                        print(game_over_message)

            # Send the state using the custom display_name
            state = get_game_state_for_player(display_name)
            conn.sendall(pickle.dumps(state))

        except EOFError:
            break
        except Exception as e:
            print(f"Error handling {display_name}: {e}")
            break

    print(f"Lost connection with {display_name}")
    if display_name in connected_players:
        connected_players.remove(display_name)
    conn.close()

while True:
    conn, addr = s.accept()
    
    if game_instance is not None:
        conn.send(pickle.dumps({"error": "Game already in progress"}))
        conn.close()
        continue

    if len(connected_players) >= 4:
        conn.send(pickle.dumps({"error": "Server is full"}))
        conn.close()
        continue

    global_id_counter += 1
    player_name = f"Player_{global_id_counter}"
    connected_players.append(player_name)
    
    print(f"New connection established from {addr}")
    
    thread = threading.Thread(target=threaded_client, args=(conn, global_id_counter))
    thread.start()