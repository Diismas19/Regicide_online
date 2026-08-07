import pygame
import sys
import os
from network import Network

print("=========================================")
print("          REGICIDE ONLINE SETUP          ")
print("=========================================")
ip_input = input("Server IP (leave blank for localhost): ").strip()
SERVER_IP = ip_input if ip_input else "127.0.0.1"

player_name_input = input("Your Name: ").strip()
PLAYER_NAME = player_name_input if player_name_input else "Unknown"
print("Starting graphical interface...\n")

# --- SCREEN SETTINGS ---
WIDTH, HEIGHT = 1280, 720
FPS = 60

# Basic Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BACKGROUND_COLOR = (40, 44, 52)

pygame.init()
pygame.font.init()

# Fonts
FONT_LARGE = pygame.font.SysFont("Arial", 36, bold=True)
FONT_MEDIUM = pygame.font.SysFont("Arial", 24)
FONT_SMALL = pygame.font.SysFont("Arial", 16)

win = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Regicide Online")

def draw_lobby(win, state, my_name):
    win.fill(BACKGROUND_COLOR)
    title = FONT_LARGE.render("REGICIDE - LOBBY", True, WHITE)
    win.blit(title, (WIDTH//2 - title.get_width()//2, 100))
    
    y_offset = 200
    for p in state.get("players_connected", []):
        color = (100, 255, 100) if p == my_name else WHITE
        text = FONT_MEDIUM.render(f"- {p}", True, color)
        win.blit(text, (WIDTH//2 - text.get_width()//2, y_offset))
        y_offset += 40
        
    info = FONT_SMALL.render("Waiting for host to start the game...", True, (200, 200, 200))
    win.blit(info, (WIDTH//2 - info.get_width()//2, HEIGHT - 100))
    
    pygame.display.update()

def draw_game(win, state, my_name, hand_gui_objects, buttons, enemy_image, table_gui_objects):
    win.fill(BACKGROUND_COLOR)
    
    # ==========================================
    # 1. THE SIDEBAR HUD (Background & Text)
    # ==========================================
    sidebar_rect = pygame.Rect(WIDTH - 300, 0, 300, HEIGHT)
    pygame.draw.rect(win, (30, 33, 39), sidebar_rect) 
    pygame.draw.line(win, (100, 100, 100), (WIDTH - 300, 0), (WIDTH - 300, HEIGHT), 2) 
    
    hud_x = WIDTH - 280
    hud_y = 20
    title_color = (150, 150, 255)
    
    # --- DECKS STATS ---
    win.blit(FONT_MEDIUM.render("DECKS", True, title_color), (hud_x, hud_y))
    hud_y += 35
    win.blit(FONT_SMALL.render(f"Tavern: {state.get('tavern_size', 0)} cards", True, WHITE), (hud_x, hud_y))
    hud_y += 25
    win.blit(FONT_SMALL.render(f"Discard: {state.get('discard_size', 0)} cards", True, WHITE), (hud_x, hud_y))
    hud_y += 25
    
    if state.get("max_hand_size") == 8:
        win.blit(FONT_SMALL.render(f"Jesters: {state.get('solo_jesters', 0)}", True, (255, 100, 255)), (hud_x, hud_y))
        hud_y += 25
        
    hud_y += 20
    
    # --- PLAYERS HANDS ---
    win.blit(FONT_MEDIUM.render("PLAYERS", True, title_color), (hud_x, hud_y))
    hud_y += 35
    hand_sizes = state.get("hand_sizes", {})
    max_size = state.get("max_hand_size", 0)
    
    for p_name, size in hand_sizes.items():
        color = (100, 255, 100) if p_name == state.get("current_turn") else WHITE
        win.blit(FONT_SMALL.render(f"{p_name}: {size}/{max_size}", True, color), (hud_x, hud_y))
        hud_y += 25
        
    hud_y += 20
    
    # --- ACTION LOG (WITH WORD WRAP FIX) ---
    win.blit(FONT_MEDIUM.render("ACTION LOG", True, title_color), (hud_x, hud_y))
    hud_y += 35
    for msg in state.get("message_log", []):
        words = msg.split(' ')
        current_line = []
        for word in words:
            test_line = ' '.join(current_line + [word])
            # Check if the text width exceeds the available sidebar space (~260px)
            if FONT_SMALL.size(test_line)[0] < 260:
                current_line.append(word)
            else:
                # Draw the current line and drop down to the next line
                win.blit(FONT_SMALL.render(' '.join(current_line), True, (200, 200, 200)), (hud_x, hud_y))
                hud_y += 20
                current_line = [word]
                
        # Draw whatever words are left over
        win.blit(FONT_SMALL.render(' '.join(current_line), True, (200, 200, 200)), (hud_x, hud_y))
        hud_y += 25 # Extra spacing between different log messages


    # ==========================================
    # 2. THE MAIN BOARD (Boss, Table, Hand)
    # ==========================================
    
    # --- DRAW THE BOSS (ENEMY) ---
    enemy_obj = state.get("current_enemy")
    if enemy_obj and enemy_image:
        enemy_x = ((WIDTH - 300) // 2) - (enemy_image.get_width() // 2)
        enemy_y = 40
        win.blit(enemy_image, (enemy_x, enemy_y))
        
        current_health = enemy_obj.health_value - state.get("enemy_damage", 0)
        attack = enemy_obj.attack_value
        shield = state.get("enemy_shield", 0)
        
        stats_text = FONT_MEDIUM.render(f"HP: {current_health}  |  ATK: {attack}  |  SHIELD: {shield}", True, (255, 100, 100))
        win.blit(stats_text, (((WIDTH - 300) // 2) - (stats_text.get_width() // 2), enemy_y + 225))
    
    # --- DRAW THE TABLE CARDS (ATTACKS) ---
    table_text = FONT_MEDIUM.render("TABLE CARDS:", True, WHITE)
    win.blit(table_text, (((WIDTH - 300) // 2) - (table_text.get_width() // 2), 285))
    
    for card_gui in table_gui_objects:
        card_gui.draw(win)
    
    # --- DRAW TURN, PHASE & REQUIRED DISCARD (NEW) ---
    turn = state.get("current_turn", "")
    phase = state.get("current_phase", "")
    turn_text = FONT_MEDIUM.render(f"TURN: {turn} | PHASE: {phase}", True, (255, 255, 100))
    win.blit(turn_text, (50, 50))
    
    # Only show the required discard value if you are taking damage
    if phase == "DISCARD" and state.get("current_turn") == my_name:
        dmg = state.get("damage_to_take", 0)
        dmg_text = FONT_MEDIUM.render(f"REQUIRED DISCARD VALUE: {dmg}", True, (255, 100, 100))
        win.blit(dmg_text, (50, 85))
    
    # --- DRAW YOUR HAND ---
    my_hand = state.get("my_hand", [])
    hand_text = FONT_MEDIUM.render(f"YOUR HAND ({len(my_hand)} cards):", True, WHITE)
    win.blit(hand_text, (50, HEIGHT - 200))
    
    for card_gui in hand_gui_objects:
        card_gui.draw(win)

    # ==========================================
    # 3. THE ACTION BUTTONS
    # ==========================================
    for btn in buttons:
        btn.draw(win)

    pygame.display.update()

def draw_end_screen(win, state, is_victory):
    # Dark red for defeat, dark gold for victory
    bg_color = (40, 50, 40) if is_victory else (50, 30, 30)
    win.fill(bg_color)
    
    title_text = "VICTORY!" if is_victory else "GAME OVER"
    text_color = (255, 215, 0) if is_victory else (255, 100, 100)
    
    title = FONT_LARGE.render(title_text, True, text_color)
    win.blit(title, (WIDTH//2 - title.get_width()//2, HEIGHT//2 - 80))
    
    # Grab the last message from the log (which usually explains who died)
    logs = state.get("message_log", [])
    if logs:
        reason_text = logs[-1]
        reason = FONT_MEDIUM.render(reason_text, True, WHITE)
        win.blit(reason, (WIDTH//2 - reason.get_width()//2, HEIGHT//2))
        
    info = FONT_SMALL.render("Press ENTER to close the game.", True, (200, 200, 200))
    win.blit(info, (WIDTH//2 - info.get_width()//2, HEIGHT - 100))
    
    pygame.display.update()

def main():
    net = Network(SERVER_IP)
    initial_data = net.player_id
    
    if not initial_data or "id" not in initial_data:
        print("Failed to connect.")
        return
        
    net.send({"command": "SET_NAME", "name": PLAYER_NAME})
    
    clock = pygame.time.Clock()
    run = True
    
    # Trackers for hand changes to avoid reloading images unnecessarily
    last_hand_strings = []
    hand_gui_objects = []

    last_enemy_str = ""
    enemy_image = None

    last_table_strings = []
    table_gui_objects = []
    
    while run:
        clock.tick(FPS)
        
        state = net.send("GET_STATE")
        if not state:
            print("Connection lost.")
            break
            
        active_buttons = []
        
        if state["status"] == "IN_PROGRESS":
            current_enemy_str = str(state.get("current_enemy", "None"))
            if current_enemy_str != last_enemy_str and current_enemy_str != "None":
                last_enemy_str = current_enemy_str
                image_path = get_card_image_path(current_enemy_str)
                try:
                    orig_img = pygame.image.load(image_path).convert_alpha()
                except FileNotFoundError:
                    orig_img = pygame.Surface((150, 210))
                    orig_img.fill((255, 50, 50))
                
                # Scale it up to look like a Boss (1.5x standard size)
                enemy_image = pygame.transform.smoothscale(orig_img, (150, 210))

            # Check if hand has changed since last frame
            current_hand = [str(c) for c in state.get("my_hand", [])]
            if current_hand != last_hand_strings:
                last_hand_strings = current_hand
                hand_gui_objects = []
                start_x = 50
                for i, card_str in enumerate(current_hand):
                    hand_gui_objects.append(CardGUI(card_str, start_x, HEIGHT - 160, i))
                    start_x += 110

            # Check if table cards have changed
            current_table = [str(c) for c in state.get("table_cards", [])]
            if current_table != last_table_strings:
                last_table_strings = current_table
                table_gui_objects = []
                
                # Calculate the starting X to perfectly center the played cards
                # Each card is 100px wide, and we space them by 110px
                total_width = len(current_table) * 110
                start_x = (WIDTH // 2) - (total_width // 2) + 5
                
                for i, card_str in enumerate(current_table):
                    # We place them at Y = 320, right between the Boss and your hand
                    table_gui_objects.append(CardGUI(card_str, start_x, 320, i))
                    start_x += 110
            
            # Create contextual buttons only if it is the player's turn
            if state.get("current_turn") == PLAYER_NAME:
                if state.get("current_phase") == "PLAY":
                    active_buttons.append(Button("PLAY", WIDTH - 180, HEIGHT - 160, 140, 40, (100, 255, 100)))
                    active_buttons.append(Button("YIELD", WIDTH - 180, HEIGHT - 110, 140, 40, (200, 200, 200)))
                elif state.get("current_phase") == "DISCARD":
                    active_buttons.append(Button("DISCARD", WIDTH - 180, HEIGHT - 160, 140, 40, (255, 100, 100)))
                
                # Jester button always available if it's your turn and you have Jesters
                if state.get("solo_jesters", 0) > 0:
                    active_buttons.append(Button("JESTER", WIDTH - 180, HEIGHT - 60, 140, 40, (180, 100, 255)))

        # Mouse Hover Logic
        mouse_pos = pygame.mouse.get_pos()
        for card_gui in hand_gui_objects:
            card_gui.is_hovered = card_gui.rect.collidepoint(mouse_pos)
                
        # --- EVENT AND CLICK LOGIC ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
                
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1: # Left click
                # 1. Card Clicks (Select/Deselect)
                for card_gui in hand_gui_objects:
                    if card_gui.rect.collidepoint(event.pos):
                        card_gui.is_selected = not card_gui.is_selected
                
                # 2. Button Clicks
                if state.get("current_turn") == PLAYER_NAME:
                    # Collect original Card objects based on selected CardGUIs
                    selected_cards = [state["my_hand"][c.index] for c in hand_gui_objects if c.is_selected]
                    
                    for btn in active_buttons:
                        if btn.is_clicked(event.pos):
                            if btn.text == "PLAY":
                                net.send({"command": "PLAY_TURN", "cards": selected_cards})
                            elif btn.text == "DISCARD":
                                net.send({"command": "DISCARD", "cards": selected_cards})
                            elif btn.text == "YIELD":
                                net.send({"command": "PLAY_TURN", "cards": []})
                            elif btn.text == "JESTER":
                                net.send({"command": "USE_JESTER"})
                
            if event.type == pygame.KEYDOWN:
                if state["status"] == "LOBBY" and initial_data["is_host"]:
                    if event.key == pygame.K_RETURN: 
                        net.send("START_GAME")
                elif state["status"] in ["GAME_OVER", "DEFEAT", "VICTORY"]:
                    if event.key == pygame.K_RETURN:
                        run = False
        
        # --- DRAWING PHASE ---
        if state["status"] == "LOBBY":
            draw_lobby(win, state, PLAYER_NAME)
        elif state["status"] == "IN_PROGRESS":
            draw_game(win, state, PLAYER_NAME, hand_gui_objects, active_buttons, enemy_image, table_gui_objects)
        elif state["status"] in ["GAME_OVER", "DEFEAT"]:
            draw_end_screen(win, state, is_victory=False)
        elif state["status"] == "VICTORY":
            draw_end_screen(win, state, is_victory=True)
            
    pygame.quit()
    sys.exit()

def get_card_image_path(card_string):
    """
    Converts the server's card string (e.g., '10 of Clubs' or 'Jester') 
    to the correct Kenney asset file path.
    """
    if "Jester" in card_string:
        # We will use the black Joker as the Jester
        return os.path.join("assets", "cards", "card_joker_black.png")
        
    # The card_string comes in the "Rank of Suit" format, e.g., "8 of Diamonds"
    parts = card_string.split(" of ")
    if len(parts) != 2:
        return os.path.join("assets", "cards", "card_back.png")
        
    rank, suit = parts[0], parts[1].lower()
    
    # Kenney uses "02" to "09", but keeps "10", "J", "Q", "K", "A"
    if rank.isdigit() and int(rank) < 10:
        rank = f"0{rank}"
        
    filename = f"card_{suit}_{rank}.png"
    return os.path.join("assets", "cards", filename)

class Button:
    def __init__(self, text, x, y, width, height, color):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color

    def draw(self, surface):
        pygame.draw.rect(surface, self.color, self.rect, border_radius=8)
        text_surf = FONT_MEDIUM.render(self.text, True, BLACK)
        surface.blit(text_surf, (self.rect.x + (self.rect.width - text_surf.get_width())//2,
                                 self.rect.y + (self.rect.height - text_surf.get_height())//2))

    def is_clicked(self, pos):
        return self.rect.collidepoint(pos)

class CardGUI:
    def __init__(self, card_string, x, y, index):
        self.card_string = card_string
        self.index = index
        
        # Loads and resizes the image (original Kenney assets are quite large)
        image_path = get_card_image_path(card_string)
        try:
            self.original_image = pygame.image.load(image_path).convert_alpha()
        except FileNotFoundError:
            # Bright pink fallback in case the image fails to load (makes bugs easy to spot)
            self.original_image = pygame.Surface((100, 140))
            self.original_image.fill((255, 0, 255)) 
            
        self.image = pygame.transform.smoothscale(self.original_image, (100, 140))
        self.rect = self.image.get_rect(topleft=(x, y))
        
        # States for animation and clicking
        self.is_selected = False
        self.is_hovered = False

    def draw(self, surface):
        # If the card is selected or hovered, it "pops up" by 15 pixels
        draw_y = self.rect.y - 15 if (self.is_selected or self.is_hovered) else self.rect.y
        
        # A bright yellow outline if the card is selected
        if self.is_selected:
            pygame.draw.rect(surface, (255, 255, 0), 
                             (self.rect.x - 2, draw_y - 2, self.rect.width + 4, self.rect.height + 4), 
                             3, border_radius=5)
            
        surface.blit(self.image, (self.rect.x, draw_y))

if __name__ == '__main__':
    main()