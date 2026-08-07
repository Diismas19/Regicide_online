import random
from models import Deck

class Game:
    def __init__(self, players):
        """
        players: list of player names or IDs (e.g., ['Alice', 'Bob', 'Charlie'])
        """
        self.players = players
        self.num_players = len(players)
        # Enemy state tracking
        self.enemy_current_damage = 0
        self.enemy_spades_shield = 0
        self.jester_active = False # True if a Jester was played against the current enemy
        
        # Determine max hand size based on rules
        if self.num_players == 1:
            self.max_hand_size = 8
        elif self.num_players == 2:
            self.max_hand_size = 7
        elif self.num_players == 3:
            self.max_hand_size = 6
        elif self.num_players == 4:
            self.max_hand_size = 5
        else:
            raise ValueError("Regicide supports 1 to 4 players.")

        # Game state lists
        self.tavern_deck = Deck.generate_tavern_deck(self.num_players)
        self.castle_deck = Deck.generate_castle_deck()
        self.discard_pile = []
        self.table_cards = []
        self.message_log = ["Game started!"]
        self.current_enemy = None
        
        # Dictionary to hold the hands of each player
        # Example: {'Alice': [Card, Card, ...], 'Bob': [Card, Card, ...]}
        self.hands = {player: [] for player in self.players}
        
        # Turn management
        self.current_player_index = 0

        # Turn phase tracking
        self.current_phase = "PLAY" # Can be "PLAY" or "DISCARD"
        self.damage_to_take = 0

        self.solo_jesters = 2 if self.num_players == 1 else 0

    def start_game(self):
        """Sets up the board to begin the game."""
        self.current_enemy = self.castle_deck.draw()
        self.deal_initial_hands()

    def deal_initial_hands(self):
        """Deals cards to all players up to their maximum hand size."""
        for _ in range(self.max_hand_size):
            for player in self.players:
                card = self.tavern_deck.draw()
                if card:
                    self.hands[player].append(card)

    def get_current_player(self):
        return self.players[self.current_player_index]
    
    def next_turn(self):
        """Moves to the next player in clockwise order."""
        self.current_player_index = (self.current_player_index + 1) % self.num_players

    def calculate_attack_damage(self, played_cards):
        """Calculates the total damage of the played cards, accounting for Clubs."""
        base_damage = sum(card.attack_value for card in played_cards)
        
        has_clubs = any(card.suit == 'Clubs' for card in played_cards)
        is_immune = (self.current_enemy.suit == 'Clubs') and not self.jester_active
        
        if has_clubs and not is_immune:
            return base_damage * 2
        return base_damage

    def resolve_enemy_defeat(self):
        """
        Checks if the enemy is defeated and handles placement (Discard or Top Tavern).
        Returns True if defeated, False otherwise.
        """
        if self.enemy_current_damage >= self.current_enemy.health_value:
            if self.enemy_current_damage == self.current_enemy.health_value:
                self.tavern_deck.add_to_top(self.current_enemy)
                self.message_log.append(f"> ROYAL DEFATED EXACTLY! {self.current_enemy} went to the Tavern.")
            else:
                self.discard_pile.append(self.current_enemy)
                self.message_log.append(f"> ROYAL DEFATED! {self.current_enemy} went to the Discard Pile.")
            
            self.discard_pile.extend(self.table_cards)
            self.table_cards = []

            # Reset enemy state
            self.enemy_current_damage = 0
            self.enemy_spades_shield = 0
            self.jester_active = False
            self.current_enemy = self.castle_deck.draw()
            
            return True
        return False

    def resolve_hearts(self, total_value):
        """
        Heals the Tavern deck by moving cards from the discard pile to the bottom.
        """
        # Check immunity
        if self.current_enemy.suit == 'Hearts' and not self.jester_active:
            return

        if not self.discard_pile:
            return

        # Shuffle the discard pile
        random.shuffle(self.discard_pile)

        # Determine how many cards we can actually heal
        cards_to_heal = min(total_value, len(self.discard_pile))
        
        healed_cards = []
        for _ in range(cards_to_heal):
            healed_cards.append(self.discard_pile.pop())
            
        # Add to the bottom of the Tavern Deck
        self.tavern_deck.add_to_bottom(healed_cards)

    def resolve_diamonds(self, total_value):
        """
        Draws cards from the Tavern deck, distributing them clockwise.
        Skips players with a full hand.
        """
        # Check immunity
        if self.current_enemy.suit == 'Diamonds' and not self.jester_active:
            return

        cards_drawn = 0
        current_idx = self.current_player_index

        while cards_drawn < total_value and not self.tavern_deck.is_empty():
            # Check if all players have full hands to prevent infinite loops
            all_full = all(len(self.hands[p]) >= self.max_hand_size for p in self.players)
            if all_full:
                break

            player = self.players[current_idx]
            
            # Draw a card if the player is not at max hand size
            if len(self.hands[player]) < self.max_hand_size:
                card = self.tavern_deck.draw()
                self.hands[player].append(card)
                cards_drawn += 1
                
            # Move to the next player clockwise
            current_idx = (current_idx + 1) % self.num_players

    def resolve_spades(self, total_value):
        """
        Increases the shield against the current enemy's attack.
        """
        # Check immunity
        if self.current_enemy.suit == 'Spades' and not self.jester_active:
            return
            
        self.enemy_spades_shield += total_value

    def calculate_damage_taken(self):
        """Calculates how much damage the current player must take from the enemy."""
        # Enemy attack minus Spades shield. Damage cannot go below zero.
        damage = max(0, self.current_enemy.attack_value - self.enemy_spades_shield)
        return damage

    def process_discard_for_damage(self, player, discarded_cards):
        """
        Processes the cards a player discards to survive the enemy attack.
        Returns True if they survived, False if they died (Game Over).
        """
        total_discard_value = sum(card.attack_value for card in discarded_cards)
        damage_to_take = self.calculate_damage_taken()
        
        # Move discarded cards from hand to the discard pile
        for card in discarded_cards:
            if card in self.hands[player]:
                self.hands[player].remove(card)
                self.discard_pile.append(card)
            
        if total_discard_value >= self.damage_to_take:
            self.current_phase = "PLAY"
            self.damage_to_take = 0
            self.message_log.append(f"{player} survived discarding: {discarded_cards}")
            return True # Player survived
        else:
            self.message_log.append(f"{player} was defeated! Game over.")
            return False # Player died, game over

    def is_valid_play(self, played_cards):
        """
        Validates if the selected cards form a legal Regicide play.
        """
        # Yielding (empty list) or playing a single card is always valid
        if not played_cards or len(played_cards) == 1:
            return True

        # Jesters cannot be combo'd with anything
        if any(card.rank == 'Jester' for card in played_cards):
            return False 

        # Separate Aces from the rest of the cards
        aces = [c for c in played_cards if c.rank == 'A']
        non_aces = [c for c in played_cards if c.rank != 'A']

        # If the play is JUST Aces (e.g., a pair of Aces), it's valid
        if not non_aces:
            return True

        # RULE: You can only add a maximum of ONE Ace to another card/combo
        if len(aces) > 1:
            return False

        # RULE: All remaining non-Ace cards must be the exact same rank
        first_rank = non_aces[0].rank
        if not all(c.rank == first_rank for c in non_aces):
            return False

        # RULE: Royals cannot be played in sets
        if first_rank in ['J', 'Q', 'K'] and len(non_aces) > 1:
            return False

        # RULE: The total value of the non-Ace cards cannot exceed 10
        if len(non_aces) > 1:
            total_non_ace_value = sum(c.attack_value for c in non_aces)
            if total_non_ace_value > 10:
                return False

        return True

    def process_turn(self, player, played_cards):
        """
        Orchestrates the 4 steps of a turn based on the Regicide rules.
        played_cards: A list of Card objects chosen by the player. Empty list means Yield.
        """
        # Step 1: Play a card or yield
        if not played_cards:
            self.damage_to_take = self.calculate_damage_taken()
            self.message_log.append(f"{player} passed their turn (Yield).")
            if self.damage_to_take > 0:
                self.current_phase = "DISCARD"
                return {"status": "yield", "damage_to_take": self.damage_to_take}
            else:
                self.next_turn()
                return {"status": "turn_complete"}

        # Remove played cards from hand and place them on the table
        for card in played_cards:
            if card in self.hands[player]:
                self.hands[player].remove(card)
            self.table_cards.append(card)

        self.message_log.append(f"{player} played: {played_cards}")

        # Check for Jester
        if any(card.rank == 'Jester' for card in played_cards):
            self.jester_active = True
            # Playing a Jester skips steps 3 and 4 entirely.
            return {"status": "jester_played"}

        total_value = sum(card.attack_value for card in played_cards)
        suits_played = [card.suit for card in played_cards]

        # Step 2: Activate suit powers
        # Order is strict: Hearts must resolve before Diamonds.
        if 'Hearts' in suits_played:
            self.resolve_hearts(total_value)
        if 'Diamonds' in suits_played:
            self.resolve_diamonds(total_value)
        if 'Spades' in suits_played:
            self.resolve_spades(total_value)

        # Step 3: Deal damage and check
        damage_dealt = self.calculate_attack_damage(played_cards)
        self.enemy_current_damage += damage_dealt
        
        if self.resolve_enemy_defeat():
            # Enemy defeated! The player skips Step 4 and goes again against the new enemy.
            return {"status": "enemy_defeated"}

        # Step 4: Suffer damage
        self.damage_to_take = self.calculate_damage_taken()
        if self.damage_to_take > 0:
            self.current_phase = "DISCARD"
            return {"status": "take_damage", "amount": self.damage_to_take}
        else:
            # Shield fully absorbed the attack. Pass turn to next player.
            self.next_turn()
            return {"status": "turn_complete"}

    def use_solo_jester(self, player):
        """
        Activates the solo Jester power: discards hand, refills to 8 cards.
        Can only be used twice per game in Solo Mode.
        """
        if self.num_players != 1 or self.solo_jesters <= 0:
            return False
            
        # Move hand to discard pile
        self.discard_pile.extend(self.hands[player])
        self.hands[player] = []
        
        # Refill to 8 cards
        for _ in range(self.max_hand_size):
            card = self.tavern_deck.draw()
            if card:
                self.hands[player].append(card)
                
        self.solo_jesters -= 1
        self.message_log.append(f"> JESTER'S POWER USED! Hand refilled. Remaining: {self.solo_jesters}.")
        return True