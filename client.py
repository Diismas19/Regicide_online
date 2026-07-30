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
        for i, card in enumerate(my_hand):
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
    """Converts a string of numbers into a list of cards."""
    parts = user_input.strip().split()
    cards = []
    try:
        indexes = [int(idx) for idx in parts]
        cards = [hand[i] for i in indexes]
    except (ValueError, IndexError):
        return None
    return cards

def main():
    print("Connecting to the server...")
    net = Network()
    initial_data = net.player_id
    
    if not initial_data or "id" not in initial_data:
        print("Failed to connect.")
        return
        
    my_id = initial_data["id"]
    is_host = initial_data["is_host"]
    
    while True:
        state = net.send("GET_STATE")
        if not state:
            print("Lost connection.")
            break
            
        print_board(state, my_id)
        
        if state["status"] == "GAME_OVER":
            break
            
        if state["status"] == "LOBBY":
            if is_host:
                # O input agora é opcional. Bater ENTER apenas roda o loop de novo (atualizando a tela).
                ans = input("Type 'start' to begin OR press ENTER to refresh lobby > ")
                if ans.strip().lower() == 'start':
                    net.send("START_GAME")
            else:
                time.sleep(1)
            continue
            
        # Sistema Inteligente de Fases
        if state["current_turn"] == my_id:
            phase = state["current_phase"]
            
            if phase == "PLAY":
                print("\nPHASE: PLAY A CARD OR YIELD")
                user_input = input("Enter card indexes (e.g. '0 2') OR type 'yield' > ")
                
                if user_input.strip().lower() == "yield":
                    net.send({"command": "PLAY_TURN", "cards": []})
                else:
                    chosen_cards = get_cards_from_input(user_input, state["my_hand"])
                    if chosen_cards is not None:
                        net.send({"command": "PLAY_TURN", "cards": chosen_cards})
                    else:
                        print("Invalid input!")
                        time.sleep(1)
                        
            elif phase == "DISCARD":
                print(f"\nPHASE: DISCARD TO SURVIVE ({state['damage_to_take']} DAMAGE PENDING)")
                user_input = input("Enter card indexes to discard (e.g. '1 3') > ")
                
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