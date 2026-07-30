import random

SUITS = ['Clubs', 'Diamonds', 'Hearts', 'Spades']
RANKS_TAVERN = ['A', '2', '3', '4', '5', '6', '7', '8', '9', '10']

class Card:
    def __init__(self, rank, suit):
        self.rank = rank
        self.suit = suit

    @property
    def attack_value(self):
        """Return the attack or discard value of the card."""
        if self.rank == 'Jester':
            return 0
        if self.rank == 'A':
            return 1
        if self.rank == 'J':
            return 10
        if self.rank == 'Q':
            return 15
        if self.rank == 'K':
            return 20
        return int(self.rank)

    @property
    def health_value(self):
        """Return the health value of the card (useful only for royal enemies)."""
        if self.rank == 'J':
            return 20
        if self.rank == 'Q':
            return 30
        if self.rank == 'K':
            return 40
        return 0

    def __str__(self):
        if self.rank == 'Jester':
            return "Jester"
        return f"{self.rank} of {self.suit}"

    def __repr__(self):
        return self.__str__()

    def __eq__(self, other):
        """Teaches Python how to compare if two cards are identical."""
        if isinstance(other, Card):
            return self.rank == other.rank and self.suit == other.suit
        return False

class Deck:
    def __init__(self, cards=None):
        self.cards = cards if cards is not None else []

    def shuffle(self):
        random.shuffle(self.cards)

    def draw(self):
        """Draws the top card of the deck (last element in the list)."""
        if not self.is_empty():
            return self.cards.pop()
        return None

    def add_to_bottom(self, cards):
        """Adds cards to the bottom of the deck (index 0). Useful for the Hearts suit power."""
        if isinstance(cards, list):
            self.cards = cards + self.cards
        else:
            self.cards.insert(0, cards)

    def add_to_top(self, card):
        """Adds a card to the top of the deck. Useful for exact-damage kills."""
        self.cards.append(card)

    def is_empty(self):
        return len(self.cards) == 0

    def __len__(self):
        return len(self.cards)

    @classmethod
    def generate_castle_deck(cls):
        """
        Creates the Castle Deck.
        Kings are placed at the bottom, then Queens, then Jacks on top.
        Since pop() draws from the end of the list, Kings go to the start of the list.
        """
        deck = cls()
        kings = [Card('K', suit) for suit in SUITS]
        queens = [Card('Q', suit) for suit in SUITS]
        jacks = [Card('J', suit) for suit in SUITS]

        # Shuffle each royal tier individually
        random.shuffle(kings)
        random.shuffle(queens)
        random.shuffle(jacks)

        # Extend the deck: Kings (index 0-3), Queens (4-7), Jacks (8-11)
        # When we pop(), we will draw a Jack first, adhering to the rules.
        deck.cards.extend(kings)
        deck.cards.extend(queens)
        deck.cards.extend(jacks)
        
        return deck

    @classmethod
    def generate_tavern_deck(cls, num_players):
        """
        Creates the Tavern Deck based on the number of players.
        Adds Animal Companions (A) and numbers 2 to 10.
        Adds Jesters based on player count.
        """
        deck = cls()
        
        # Add standard cards and Animal Companions
        for suit in SUITS:
            for rank in RANKS_TAVERN:
                deck.cards.append(Card(rank, suit))

        # Add Jesters based on setup rules
        if num_players == 3:
            deck.cards.append(Card('Jester', 'None'))
        elif num_players == 4:
            deck.cards.append(Card('Jester', 'None'))
            deck.cards.append(Card('Jester', 'None'))
        # 1 or 2 players have 0 Jesters in the Tavern Deck

        deck.shuffle()
        return deck