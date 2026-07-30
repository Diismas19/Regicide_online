import socket
import threading
import pickle
from game import Game

# Server configuration
SERVER_IP = "127.0.0.1"
PORT = 5555

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
try:
    s.bind((SERVER_IP, PORT))
except socket.error as e:
    print(f"Error binding socket: {e}")

s.listen(4)
print("==================================================")
print("SERVER STARTED!")
print(f"Listening for connections on {SERVER_IP}:{PORT}...")
print("==================================================")

connected_players = []
game_instance = None
global_id_counter = 0

# Game Over control
game_over = False
game_over_message = ""

def get_game_state_for_player(player_name):
    """
    Builds a secure state dictionary for a specific player.
    """
    if not game_instance:
        return {"status": "LOBBY", "players_connected": connected_players}
        
    if game_over:
        return {"status": "GAME_OVER", "message": game_over_message}

    return {
        "status": "IN_PROGRESS",
        "current_enemy": game_instance.current_enemy,
        "enemy_damage": game_instance.enemy_current_damage,
        "enemy_shield": game_instance.enemy_spades_shield,
        "table_cards": game_instance.table_cards,
        "my_hand": game_instance.hands.get(player_name, []),
        "current_turn": game_instance.get_current_player(),
        "current_phase": game_instance.current_phase,
        "damage_to_take": game_instance.damage_to_take,
        "discard_size": len(game_instance.discard_pile),
        "tavern_size": len(game_instance.tavern_deck)
    }

def threaded_client(conn, player_id):
    global game_instance, game_over, game_over_message
    player_name = f"Player_{player_id}"
    is_host = (player_id == 1)
    
    conn.send(pickle.dumps({"id": player_name, "is_host": is_host}))
    
    while True:
        try:
            data = pickle.loads(conn.recv(4096))
            if not data:
                break
            
            # Support for dictionaries (new standard) or strings (old standard)
            if isinstance(data, dict):
                command = data.get("command")
                payload = data
            else:
                command = data
                payload = {}

            # Process Commands
            if command == "GET_STATE":
                pass # Just sends the state back at the end of the loop
            
            elif command == "START_GAME":
                if is_host and not game_instance:
                    print(f"\n>>> {player_name} (Host) started the game! <<<")
                    game_instance = Game(connected_players)
                    game_instance.start_game()
                    
            elif command == "PLAY_TURN":
                if game_instance and game_instance.get_current_player() == player_name:
                    cards = payload.get("cards", [])
                    print(f"\n{player_name} played: {cards}")
                    
                    turn_result = game_instance.process_turn(player_name, cards)
                    
                    # Check for victory (no more royals in the castle)
                    if game_instance.current_enemy is None:
                        game_over = True
                        game_over_message = "VICTORY! All monarchs defeated!"
                        print(game_over_message)
                        
            elif command == "DISCARD":
                if game_instance and game_instance.get_current_player() == player_name:
                    cards = payload.get("cards", [])
                    print(f"\n{player_name} discarded to survive: {cards}")
                    
                    survived = game_instance.process_discard_for_damage(player_name, cards)
                    
                    if survived:
                        game_instance.next_turn()
                    else:
                        game_over = True
                        game_over_message = f"GAME OVER! {player_name} was defeated by the royal."
                        print(game_over_message)
                        
            else:
                print(f"Unknown command received: {command}")

            # Always return the secure and updated board state
            state = get_game_state_for_player(player_name)
            conn.sendall(pickle.dumps(state))

        except EOFError:
            break
        except Exception as e:
            print(f"Error handling {player_name}: {e}")
            break

    print(f"Lost connection with {player_name}")
    if player_name in connected_players:
        connected_players.remove(player_name)
    conn.close()

# The Main Server Loop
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
    
    print(f"New connection established: {player_name} from {addr}")
    
    thread = threading.Thread(target=threaded_client, args=(conn, global_id_counter))
    thread.start()