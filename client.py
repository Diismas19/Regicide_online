import os
import time
from network import Network

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def print_board(state, my_id):
    clear_screen()
    print("==================================================")
    print(f"             REGICIDE - {my_id}             ")
    print("==================================================")
    
    if state["status"] == "LOBBY":
        print("Status: LOBBY")
        print("Players Connected:")
        for p in state["players_connected"]:
            print(f" - {p}")
        print("==================================================\n")
        return

    elif state["status"] == "GAME_OVER":
        print("\n                 GAME OVER                ")
        print(f"       {state['message']}       ")
        print("==================================================\n")
        return

    enemy = state["current_enemy"]
    print(f"CURRENT ENEMY : {enemy}")
    print(f"HEALTH        : {enemy.health_value - state['enemy_damage']} / {enemy.health_value}")
    print(f"ATTACK        : {enemy.attack_value}")
    print(f"SPADES SHIELD : {state['enemy_shield']}")
    print("--------------------------------------------------")
    print(f"Tavern Deck: {state['tavern_size']} cards | Discard Pile: {state['discard_size']} cards")
    if state["max_hand_size"] == 8:
        print(f"SOLO JESTERS REMAINING: {state['solo_jesters']}")
    print("--------------------------------------------------")

    print("PLAYERS HANDS:")
    for player_name, size in state["hand_sizes"].items():
        print(f" - {player_name}: {size}/{state['max_hand_size']} cards")
    print("--------------------------------------------------")
    
    print("ACTION LOG:")
    for msg in state["message_log"]:
        print(f" {msg}")
    print("--------------------------------------------------")
    
    print("TABLE CARDS:")
    if not state["table_cards"]:
        print(" (Empty)")
    else:
        for card in state["table_cards"]:
            print(f" - {card}")
    print("==================================================")
    
    print("\nYOUR HAND:")
    my_hand = state["my_hand"]
    if not my_hand:
        print(" (Empty)")
    else:
        for i, card in enumerate(my_hand, start=1):
            print(f" [{i}] {card}")
            
    print("\n==================================================")
    current_turn = state["current_turn"]
    if current_turn == my_id:
        print(" >>> IT IS YOUR TURN! <<<")
        if state["current_phase"] == "DISCARD":
            print(f" WARNING: You must discard {state['damage_to_take']} value to survive!")
    else:
        print(f" Waiting for {current_turn} to play...")
    print("==================================================")

def get_cards_from_input(user_input, hand):
    parts = user_input.strip().split()
    cards = []
    try:
        indexes = [int(idx) - 1 for idx in parts]

        if any(idx < 0 for idx in indexes):
            return None
            
        cards = [hand[i] for i in indexes]
    except (ValueError, IndexError):
        return None
    return cards

def main():
    clear_screen()
    print("==================================================")
    print("             REGICIDE - GAME SETUP                ")
    print("==================================================")
    
    ip_input = input("Enter Server IP (leave blank for localhost): ").strip()
    server_ip = ip_input if ip_input else "127.0.0.1"
    
    player_name = input("Enter your Name: ").strip()
    if not player_name:
        player_name = "Unknown"
        
    print("\nConnecting to the server...")
    net = Network(server_ip)
    initial_data = net.player_id
    
    if not initial_data or "id" not in initial_data:
        print("Failed to connect. Is the server running and IP correct?")
        return
        
    is_host = initial_data["is_host"]
    
    # Send custom name to the server immediately
    net.send({"command": "SET_NAME", "name": player_name})
    
    while True:
        state = net.send("GET_STATE")
        if not state:
            print("Lost connection.")
            break
            
        # We pass player_name to print_board so the UI shows the custom name
        print_board(state, player_name)
        
        if state["status"] == "GAME_OVER":
            break
            
        if state["status"] == "LOBBY":
            if is_host:
                ans = input("Type 'start' to begin OR press ENTER to refresh lobby > ")
                if ans.strip().lower() == 'start':
                    net.send("START_GAME")
            else:
                time.sleep(1)
            continue
            
        if state["current_turn"] == player_name:
            phase = state["current_phase"]
            
            if phase == "PLAY":
                print("\nPHASE: PLAY A CARD OR YIELD")
                user_input = input("Enter card indexes (e.g. '1 3') OR type 'yield' > ")
                
                if user_input.strip().lower() == "yield":
                    net.send({"command": "PLAY_TURN", "cards": []})
                elif user_input.strip().lower() == "jester":
                    net.send({"command": "USE_JESTER"})
                else:
                    chosen_cards = get_cards_from_input(user_input, state["my_hand"])
                    if chosen_cards is not None:
                        net.send({"command": "PLAY_TURN", "cards": chosen_cards})
                    else:
                        print("Invalid input!")
                        time.sleep(1)
                        
            elif phase == "DISCARD":
                print(f"\nPHASE: DISCARD TO SURVIVE ({state['damage_to_take']} DAMAGE PENDING)")
                user_input = input("Enter card indexes to discard (e.g. '2 4') > ")
                
                chosen_cards = get_cards_from_input(user_input, state["my_hand"])
                if chosen_cards is not None:
                    net.send({"command": "DISCARD", "cards": chosen_cards})
                else:
                    print("Invalid input!")
                    time.sleep(1)
        else:
            time.sleep(1)

if __name__ == '__main__':
    main()