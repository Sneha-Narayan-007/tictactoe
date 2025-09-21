import pygame
import sys
import random


pygame.init()
pygame.mixer.init()
screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
SCREEN_WIDTH, SCREEN_HEIGHT = screen.get_size()
clock = pygame.time.Clock()


import os

BASE = os.path.dirname(__file__)
MOVE_SOUND = os.path.join(BASE, "asset","sound/game-music-loop-6-144641.mp3")
WIN_SOUND = os.path.join(BASE, "asset","sound/engine-47745.mp3")
BG_IMAGE_PATH = os.path.join(BASE, "asset","cool-geometric-triangular-hallway-3d-rendering.jpg")
GRID_BG_IMAGE_PATH = os.path.join(BASE,"asset","1873.jpg")
X_IMAGE_PATH = os.path.join(BASE, "asset","vecteezy_watercolor-alphabet-lettering-x_46635495.png")
O_IMAGE_PATH = os.path.join(BASE, "asset","vecteezy_watercolor-alphabet-lettering-o_46635440.png")


move_sound = pygame.mixer.Sound(MOVE_SOUND)
win_sound = pygame.mixer.Sound(WIN_SOUND)

font = pygame.font.SysFont("comicsansms", 60)
button_font = pygame.font.SysFont("algerian", 50)
turn_font = pygame.font.SysFont("calibri", 40)
name_font = pygame.font.SysFont("calibri", 35)


WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
X_COLOR = (220, 20, 60)
O_COLOR = (65, 105, 225)
LINE_COLOR = (30, 30, 30)
BG_COLOR = (230, 230, 230)


try:
    bg_image = pygame.image.load(BG_IMAGE_PATH)
    bg_image = pygame.transform.scale(bg_image, (SCREEN_WIDTH, SCREEN_HEIGHT))
except:
    bg_image = None

try:
    grid_bg_image = pygame.image.load(GRID_BG_IMAGE_PATH)
    grid_bg_image = pygame.transform.scale(grid_bg_image, (SCREEN_WIDTH, SCREEN_HEIGHT))
except:
    grid_bg_image = None

# === SYMBOL IMAGES ===
try:
    x_img = pygame.image.load(X_IMAGE_PATH)
    x_img = pygame.transform.scale(x_img, (80, 80))
    o_img = pygame.image.load(O_IMAGE_PATH)
    o_img = pygame.transform.scale(o_img, (80, 80))
except:
    x_img = o_img = None

player1_name = "Player X"
player2_name = "Player O"
scores = {"X": 0, "O": 0}

# === GAME LOGIC ===
def get_winner(board, size):
    for i in range(size):
        if board[i].count(board[i][0]) == size and board[i][0] != '':
            return board[i][0]
        if all(board[j][i] == board[0][i] != '' for j in range(size)):
            return board[0][i]

    if all(board[i][i] == board[0][0] != '' for i in range(size)):
        return board[0][0]
    if all(board[i][size - i - 1] == board[0][size - 1] != '' for i in range(size)):
        return board[0][size - 1]
    return None

def draw_grid(size, cell_size, offset_x, offset_y):
    for i in range(size + 1):
        pygame.draw.line(screen, LINE_COLOR, (offset_x, offset_y + i * cell_size), (offset_x + size * cell_size, offset_y + i * cell_size), 6)
        pygame.draw.line(screen, LINE_COLOR, (offset_x + i * cell_size, offset_y), (offset_x + i * cell_size, offset_y + size * cell_size), 6)
        pygame.draw.line(screen, WHITE, (offset_x, offset_y + i * cell_size + 2), (offset_x + size * cell_size, offset_y + i * cell_size + 2), 2)
        pygame.draw.line(screen, WHITE, (offset_x + i * cell_size + 2, offset_y), (offset_x + i * cell_size + 2, offset_y + size * cell_size), 2)

def draw_symbols(board, size, cell_size, offset_x, offset_y):
    for row in range(size):
        for col in range(size):
            symbol = board[row][col]
            x = offset_x + col * cell_size + cell_size // 2
            y = offset_y + row * cell_size + cell_size // 2
            if symbol == 'X' and x_img:
                screen.blit(x_img, (x - 40, y - 40))
            elif symbol == 'O' and o_img:
                screen.blit(o_img, (x - 40, y - 40))
            elif symbol == 'X':
                pygame.draw.line(screen, X_COLOR, (x-30, y-30), (x+30, y+30), 6)
                pygame.draw.line(screen, X_COLOR, (x+30, y-30), (x-30, y+30), 6)
            elif symbol == 'O':
                pygame.draw.circle(screen, O_COLOR, (x, y), 40, 6)

def ai_move(board, size):
    empty = [(r, c) for r in range(size) for c in range(size) if board[r][c] == '']
    if empty:
        return random.choice(empty)
    return None

def show_message(text):
    msg = font.render(text, True, BLACK)
    rect = msg.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 - 100))
    screen.blit(msg, rect)
    pygame.display.update()
    pygame.time.delay(2000)

def game_loop(grid_size, vs_ai):
    global scores
    cell_size = min(SCREEN_WIDTH, SCREEN_HEIGHT) // (grid_size + 2)
    board_pixel_size = cell_size * grid_size
    offset_x = (SCREEN_WIDTH - board_pixel_size) // 2
    offset_y = (SCREEN_HEIGHT - board_pixel_size) // 2

    board = [['' for _ in range(grid_size)] for _ in range(grid_size)]
    player = 'X'
    running = True
    moves = 0
    game_over = False

    reset_button = pygame.Rect(SCREEN_WIDTH//2 - 100, SCREEN_HEIGHT - 100, 200, 60)

    while running:
        if grid_bg_image:
          screen.blit(grid_bg_image, (0, 0))

          draw_grid(grid_size, cell_size, offset_x, offset_y)  # <-- fix
          draw_symbols(board, grid_size, cell_size, offset_x, offset_y)  # <-- fix
        else:
            screen.fill(BG_COLOR)
            draw_grid(grid_size, cell_size, offset_x, offset_y)
            draw_symbols(board, grid_size, cell_size, offset_x, offset_y)

        if not game_over:
            turn_text = f"{player1_name if player == 'X' else player2_name}'s Turn ({player})"
            turn_msg = turn_font.render(turn_text, True, WHITE)
            screen.blit(turn_msg, (SCREEN_WIDTH // 2 - 180, 40))

            score_text = name_font.render(f"{player1_name}: {scores['X']}  |  {player2_name}: {scores['O']}", True, WHITE)
            screen.blit(score_text, (SCREEN_WIDTH // 2 - 200, SCREEN_HEIGHT - 40))

        if game_over:
            pygame.draw.rect(screen, (0, 120, 0), reset_button)
            label = button_font.render("Reset", True, WHITE)
            screen.blit(label, (reset_button.x + 40, reset_button.y + 10))

            # --- Draw Back Button ---
            back_btn = pygame.Rect(50, SCREEN_HEIGHT - 80, 150, 50)
            pygame.draw.rect(screen, (128, 0, 0), back_btn)  # Red button
            back_label = button_font.render("Back", True, WHITE)
            screen.blit(back_label, (back_btn.x + 20, back_btn.y + 10))

        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return
            if event.type == pygame.MOUSEBUTTONDOWN:
                # Handle back button click
                if game_over:
                    if reset_button.collidepoint(event.pos):
                        game_loop(grid_size, vs_ai)
                        return
                    back_btn = pygame.Rect(50, SCREEN_HEIGHT - 80, 150, 50)
                    if back_btn.collidepoint(event.pos):
                        mode_menu()
                        return  # Go back to level_menu

                # Handle normal game click
                if not game_over:
                    x, y = pygame.mouse.get_pos()
                    col = (x - offset_x) // cell_size
                    row = (y - offset_y) // cell_size
                    if 0 <= row < grid_size and 0 <= col < grid_size and board[row][col] == '':
                        board[row][col] = player
                        move_sound.play()
                        moves += 1
                        winner = get_winner(board, grid_size)
                        if winner or moves == grid_size * grid_size:
                            game_over = True
                            win_sound.play()
                            if winner:
                                scores[winner] += 1
                                show_message(f"Congratulations! {winner} wins!")
                            else:
                                show_message("It's a Draw!")
                        player = 'O' if player == 'X' else 'X'

            if event.type == pygame.MOUSEBUTTONDOWN:
                if game_over and reset_button.collidepoint(event.pos):
                    game_loop(grid_size, vs_ai)
                    return
                if not game_over:
                    x, y = pygame.mouse.get_pos()
                    col = (x - offset_x) // cell_size
                    row = (y - offset_y) // cell_size
                    if 0 <= row < grid_size and 0 <= col < grid_size and board[row][col] == '':
                        board[row][col] = player
                        move_sound.play()
                        moves += 1
                        winner = get_winner(board, grid_size)
                        if winner or moves == grid_size * grid_size:
                            game_over = True
                            win_sound.play()
                            if winner:
                                scores[winner] += 1
                                show_message(f"Congratulations! {winner} wins!")
                            else:
                                show_message("It's a Draw!")
                        player = 'O' if player == 'X' else 'X'

        if vs_ai and player == 'O' and not game_over:
            pygame.time.delay(300)
            row, col = ai_move(board, grid_size)
            if board[row][col] == '':
                board[row][col] = 'O'
                move_sound.play()
                moves += 1
                winner = get_winner(board, grid_size)
                if winner or moves == grid_size * grid_size:
                    game_over = True
                    win_sound.play()
                    if winner:
                        scores[winner] += 1
                        show_message(f"Congratulations! {winner} wins!")
                    else:
                        show_message("It's a Draw!")
                player = 'X'

        clock.tick(30)

def level_menu(vs_ai):
    while True:
        if bg_image:
            screen.blit(bg_image, (0, 0))
        else:
            screen.fill(BG_COLOR)

        title = font.render("Choose Level", True, WHITE)
        screen.blit(title, (SCREEN_WIDTH//2 - 180, 100))

        buttons = {
            "3x3": pygame.Rect(SCREEN_WIDTH//2 - 100, 250, 200, 60),
            "4x4": pygame.Rect(SCREEN_WIDTH//2 - 100, 350, 200, 60),
            "5x5": pygame.Rect(SCREEN_WIDTH//2 - 100, 450, 200, 60)
        }

        for txt, rect in buttons.items():
            pygame.draw.rect(screen, (0, 0, 128), rect)
            label = button_font.render(txt, True, WHITE)
            screen.blit(label, (rect.x + 40, rect.y + 10))

        # ✅ Now draw back button only once
        back_btn = pygame.Rect(50, 40, 120, 50)
        pygame.draw.rect(screen, (128, 0, 0), back_btn)
        back_label = name_font.render("Back", True, WHITE)
        screen.blit(back_label, (back_btn.x + 20, back_btn.y + 10))

        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if back_btn.collidepoint(event.pos):
                    level_menu(vs_ai)
                    return  # Go back to level_menu

            if event.type == pygame.MOUSEBUTTONDOWN:
                for txt, rect in buttons.items():
                    if rect.collidepoint(event.pos):
                        game_loop(int(txt[0]), vs_ai)
                        return

def mode_menu():
    global player1_name, player2_name
    input_box1 = pygame.Rect(SCREEN_WIDTH//2 - 150, 200, 300, 50)
    input_box2 = pygame.Rect(SCREEN_WIDTH//2 - 150, 270, 300, 50)
    color_inactive = pygame.Color('lightskyblue3')
    color_active = pygame.Color('dodgerblue2')
    color1 = color2 = color_inactive
    active1 = active2 = False
    text1 = text2 = ''

    while True:
        screen.blit(bg_image, (0, 0)) if bg_image else screen.fill(BG_COLOR)
        title = font.render("TIC TAC TOE", True, WHITE)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 50))
        screen.blit(title, title_rect)

        subtitle = name_font.render("Enter Player Names", True, WHITE)
        subtitle_rect = subtitle.get_rect(center=(SCREEN_WIDTH // 2, 120))
        screen.blit(subtitle, subtitle_rect)

        for box, color, text in [(input_box1, color1, text1), (input_box2, color2, text2)]:
            pygame.draw.rect(screen, (50, 50, 50), box)  # background color
            pygame.draw.rect(screen, color, box, 2)  # border
            txt_surface = name_font.render(text, True, WHITE)
            screen.blit(txt_surface, (box.x + 5, box.y + 10))

        play_ai_btn = pygame.Rect(SCREEN_WIDTH//2 - 200, 350, 400, 60)
        play_friend_btn = pygame.Rect(SCREEN_WIDTH//2 - 200, 420, 400, 60)

        for txt, rect in [("Play With AI", play_ai_btn), ("Play With Friend", play_friend_btn)]:
            pygame.draw.rect(screen, (0, 100, 100), rect)
            label = button_font.render(txt, True, WHITE)
            screen.blit(label, (rect.x + 30, rect.y + 10))

        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                active1 = input_box1.collidepoint(event.pos)
                active2 = input_box2.collidepoint(event.pos)
                color1 = color_active if active1 else color_inactive
                color2 = color_active if active2 else color_inactive

                if play_ai_btn.collidepoint(event.pos):
                    player1_name = text1 or "Player X"
                    player2_name = "Computer"
                    level_menu(True)
                    return
                if play_friend_btn.collidepoint(event.pos):
                    player1_name = text1 or "Player X"
                    player2_name = text2 or "Player O"
                    level_menu(False)
                    return

            if event.type == pygame.KEYDOWN:
                if active1:
                    if event.key == pygame.K_BACKSPACE:
                        text1 = text1[:-1]
                    else:
                        text1 += event.unicode
                elif active2:
                    if event.key == pygame.K_BACKSPACE:
                        text2 = text2[:-1]
                    else:
                        text2 += event.unicode

mode_menu()

