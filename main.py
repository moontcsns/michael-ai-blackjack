import random
from enum import Enum
import pygame
import pgzrun

WIDTH = 1200
HEIGHT = 800
TITLE = "Blackjack"

# Colors
GREEN = (0, 100, 0)
DARK_GREEN = (0, 60, 0)
WHITE = (255, 255, 255)
LIGHT_GRAY = (220, 220, 220)
DARK_GRAY = (50, 50, 50)
RED = (200, 0, 0)
BLACK = (0, 0, 0)
GOLD = (255, 215, 0)
LIGHT_GREEN = (100, 200, 100)

class GameState(Enum):
    BETTING = 1
    PLAYER_TURN = 2
    DEALER_TURN = 3
    ROUND_OVER = 4

class Game:
    def __init__(self):
        self.balance = 1000
        self.bet = 0
        self.deck = self.new_deck()
        self.player_hand = []
        self.dealer_hand = []
        self.game_state = GameState.BETTING
        self.message = "Enter bet amount and press DEAL"
        self.bet_input = ""
        self.result = ""
        self.button_hit = pygame.Rect(150, 680, 120, 50)
        self.button_stand = pygame.Rect(290, 680, 120, 50)
        self.button_double = pygame.Rect(430, 680, 120, 50)
        self.button_split = pygame.Rect(570, 680, 120, 50)
        self.button_deal = pygame.Rect(150, 720, 140, 50)
        self.button_new_bet = pygame.Rect(310, 720, 140, 50)
        self.can_split = False
        self.can_double = True

    def new_deck(self):
        ranks = ['A','2','3','4','5','6','7','8','9','10','J','Q','K']
        suits = ['S','H','D','C']
        deck = [(r, s) for s in suits for r in ranks] * 6
        random.shuffle(deck)
        return deck

    def card_value(self, rank):
        if rank in ('J','Q','K'): return 10
        if rank == 'A': return 11
        return int(rank)

    def hand_value(self, hand):
        total = sum(self.card_value(r) for r, _ in hand)
        aces = sum(1 for r, _ in hand if r == 'A')
        while total > 21 and aces:
            total -= 10
            aces -= 1
        return total

    def is_pair(self, hand):
        return len(hand) == 2 and self.card_value(hand[0][0]) == self.card_value(hand[1][0])

    def deal_new_hand(self):
        if len(self.deck) < 78:
            self.deck = self.new_deck()
        self.player_hand = [self.deck.pop(), self.deck.pop()]
        self.dealer_hand = [self.deck.pop(), self.deck.pop()]
        self.can_split = self.is_pair(self.player_hand)
        self.can_double = True
        self.result = ""

        if self.hand_value(self.player_hand) == 21:
            self.game_state = GameState.DEALER_TURN
            self.play_dealer()
        else:
            self.game_state = GameState.PLAYER_TURN
            self.message = "Your turn"

    def hit(self):
        if self.game_state == GameState.PLAYER_TURN:
            self.player_hand.append(self.deck.pop())
            self.can_double = False
            if self.hand_value(self.player_hand) >= 21:
                self.game_state = GameState.DEALER_TURN
                self.play_dealer()

    def stand(self):
        if self.game_state == GameState.PLAYER_TURN:
            self.game_state = GameState.DEALER_TURN
            self.play_dealer()

    def double(self):
        if self.game_state == GameState.PLAYER_TURN and self.can_double:
            self.balance -= self.bet
            self.bet *= 2
            self.player_hand.append(self.deck.pop())
            self.game_state = GameState.DEALER_TURN
            self.play_dealer()

    def split(self):
        if self.game_state == GameState.PLAYER_TURN and self.can_split and len(self.player_hand) == 2:
            # Simplified: just hit the first hand and move to dealer
            card1 = self.player_hand[0]
            card2 = self.player_hand[1]
            self.player_hand = [card1, self.deck.pop()]
            self.balance -= self.bet
            self.game_state = GameState.DEALER_TURN
            self.play_dealer()

    def play_dealer(self):
        self.game_state = GameState.DEALER_TURN
        while self.hand_value(self.dealer_hand) < 17:
            self.dealer_hand.append(self.deck.pop())
        self.determine_winner()

    def determine_winner(self):
        self.game_state = GameState.ROUND_OVER
        player_total = self.hand_value(self.player_hand)
        dealer_total = self.hand_value(self.dealer_hand)

        if player_total > 21:
            self.result = "BUST! You lose"
        elif dealer_total > 21:
            self.result = "Dealer busted! You win!"
            if len(self.player_hand) == 2 and player_total == 21:
                self.balance += int(self.bet * 2.5)
            else:
                self.balance += self.bet * 2
        elif player_total > dealer_total:
            self.result = "You win!"
            if len(self.player_hand) == 2 and player_total == 21:
                self.balance += int(self.bet * 2.5)
            else:
                self.balance += self.bet * 2
        elif player_total < dealer_total:
            self.result = "Dealer wins!"
        else:
            self.result = "Push (tie)"
            self.balance += self.bet

game = Game()

def draw():
    screen.fill(GREEN)

    # Draw felt pattern
    pygame.draw.rect(screen.surface, DARK_GREEN, (30, 30, WIDTH - 60, HEIGHT - 60), 3)

    # Header with title and stats
    screen.draw.text("BLACKJACK", (WIDTH // 2 - 140, 20), fontsize=56, color=GOLD, bold=True)

    # Balance and bet info box
    balance_text = f"Balance: ${game.balance}"
    bet_text = f"Bet: ${game.bet}"
    screen.draw.text(balance_text, (50, 75), fontsize=18, color=LIGHT_GRAY, bold=True)
    screen.draw.text(bet_text, (WIDTH - 250, 75), fontsize=18, color=GOLD, bold=True)

    # Divider line
    pygame.draw.line(screen.surface, LIGHT_GRAY, (50, 110), (WIDTH - 50, 110), 2)

    # Dealer's hand section
    screen.draw.text("DEALER", (50, 140), fontsize=20, color=GOLD, bold=True)
    draw_hand(game.dealer_hand, 100, 185, show_hidden=(game.game_state in [GameState.PLAYER_TURN, GameState.BETTING]))
    if game.game_state not in [GameState.BETTING]:
        dealer_value = game.hand_value(game.dealer_hand)
        dealer_text = f"Total: {dealer_value}"
        screen.draw.text(dealer_text, (100, 330), fontsize=20, color=LIGHT_GREEN, bold=True)

    # Player's hand section
    screen.draw.text("YOUR HAND", (50, 400), fontsize=20, color=GOLD, bold=True)
    draw_hand(game.player_hand, 100, 445)
    if game.player_hand:
        player_value = game.hand_value(game.player_hand)
        color = RED if player_value > 21 else LIGHT_GREEN
        player_text = f"Total: {player_value}"
        screen.draw.text(player_text, (100, 590), fontsize=20, color=color, bold=True)

    # Game status
    pygame.draw.line(screen.surface, LIGHT_GRAY, (50, 620), (WIDTH - 50, 620), 1)

    if game.message:
        screen.draw.text(game.message, (50, 635), fontsize=16, color=LIGHT_GRAY)

    if game.result:
        result_color = LIGHT_GREEN if "win" in game.result.lower() else RED if "lose" in game.result.lower() or "bust" in game.result.lower() else LIGHT_GRAY
        screen.draw.text(game.result, (50, 660), fontsize=22, color=result_color, bold=True)

    # Buttons
    if game.game_state == GameState.BETTING:
        screen.draw.text("Enter bet:", (70, 728), fontsize=14, color=LIGHT_GRAY)
        bet_input_box = pygame.Rect(180, 720, 130, 40)
        pygame.draw.rect(screen.surface, DARK_GRAY, bet_input_box)
        pygame.draw.rect(screen.surface, LIGHT_GRAY, bet_input_box, 2)
        screen.draw.text(game.bet_input, (190, 728), fontsize=16, color=GOLD, bold=True)
        draw_button(game.button_deal, "DEAL")
    elif game.game_state == GameState.PLAYER_TURN:
        draw_button(game.button_hit, "HIT")
        draw_button(game.button_stand, "STAND")
        if game.can_double:
            draw_button(game.button_double, "DOUBLE")
        if game.can_split:
            draw_button(game.button_split, "SPLIT")
    elif game.game_state == GameState.ROUND_OVER:
        draw_button(game.button_new_bet, "NEW HAND")

def draw_hand(hand, x, y, show_hidden=False):
    for i, (rank, suit) in enumerate(hand):
        card_x = x + i * 85
        draw_card(card_x, y, rank, suit, hidden=(i == 1 and show_hidden))

def draw_card(x, y, rank, suit, hidden=False):
    card_width = 70
    card_height = 100
    corner_radius = 5

    if not hidden:
        # Card background
        pygame.draw.rect(screen.surface, WHITE, (x, y, card_width, card_height))
        # Card border
        pygame.draw.rect(screen.surface, BLACK, (x, y, card_width, card_height), 2)
        # Shadow
        pygame.draw.line(screen.surface, (200, 200, 200), (x + card_width, y + 3), (x + card_width, y + card_height), 2)

        # Suit color (red for hearts/diamonds, black for clubs/spades)
        suit_color = RED if suit in ['H', 'D'] else BLACK

        # Suit symbols
        suit_symbol = {'S': '♠', 'H': '♥', 'D': '♦', 'C': '♣'}[suit]

        # Top-left rank and suit
        screen.draw.text(rank, (x + 5, y + 3), fontsize=14, color=suit_color, bold=True)
        screen.draw.text(suit_symbol, (x + 5, y + 18), fontsize=12, color=suit_color)

        # Center suit (large)
        screen.draw.text(suit_symbol, (x + 20, y + 40), fontsize=24, color=suit_color)

        # Bottom-right rank and suit (upside down effect - just position)
        screen.draw.text(rank, (x + 50, y + 80), fontsize=14, color=suit_color, bold=True)
        screen.draw.text(suit_symbol, (x + 51, y + 65), fontsize=12, color=suit_color)
    else:
        # Hidden card (back design)
        pygame.draw.rect(screen.surface, (30, 80, 140), (x, y, card_width, card_height))
        pygame.draw.rect(screen.surface, LIGHT_GRAY, (x, y, card_width, card_height), 2)
        # Pattern on back
        for i in range(5):
            pygame.draw.line(screen.surface, (60, 120, 200), (x + 10, y + 10 + i*15), (x + card_width - 10, y + 10 + i*15), 1)

def draw_button(rect, text):
    # Button background with gradient effect (darker edges)
    pygame.draw.rect(screen.surface, (100, 200, 100), rect)
    # Top highlight
    pygame.draw.line(screen.surface, (150, 255, 150), (rect.x + 2, rect.y + 2), (rect.x + rect.width - 2, rect.y + 2), 2)
    # Border
    pygame.draw.rect(screen.surface, DARK_GRAY, rect, 3)
    # Shadow
    pygame.draw.line(screen.surface, (30, 100, 30), (rect.x + 2, rect.y + rect.height - 2), (rect.x + rect.width - 2, rect.y + rect.height - 2), 2)
    # Text
    text_color = WHITE
    screen.draw.text(text, (rect.x + rect.width // 2 - len(text) * 4, rect.y + rect.height // 2 - 8), fontsize=14, color=text_color, bold=True)

def on_mouse_down(pos):
    if game.game_state == GameState.BETTING:
        if game.button_deal.collidepoint(pos):
            if game.bet_input.isdigit() and int(game.bet_input) > 0 and int(game.bet_input) <= game.balance:
                game.bet = int(game.bet_input)
                game.balance -= game.bet
                game.bet_input = ""
                game.deal_new_hand()
    elif game.game_state == GameState.PLAYER_TURN:
        if game.button_hit.collidepoint(pos):
            game.hit()
        elif game.button_stand.collidepoint(pos):
            game.stand()
        elif game.button_double.collidepoint(pos) and game.can_double:
            game.double()
        elif game.button_split.collidepoint(pos) and game.can_split:
            game.split()
    elif game.game_state == GameState.ROUND_OVER:
        if game.button_new_bet.collidepoint(pos):
            game.game_state = GameState.BETTING
            game.message = "Enter bet amount and press DEAL"
            game.bet_input = ""

def on_key_down(key):
    if game.game_state == GameState.BETTING:
        if key == pygame.K_BACKSPACE:
            game.bet_input = game.bet_input[:-1]
        elif pygame.K_0 <= key <= pygame.K_9:
            if len(game.bet_input) < 4:
                game.bet_input += chr(key)
        elif key == pygame.K_RETURN:
            if game.bet_input.isdigit() and int(game.bet_input) > 0 and int(game.bet_input) <= game.balance:
                game.bet = int(game.bet_input)
                game.balance -= game.bet
                game.bet_input = ""
                game.deal_new_hand()

pgzrun.go()
