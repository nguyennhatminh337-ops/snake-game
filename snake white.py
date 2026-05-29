import pygame
import numpy as np
import cv2
import random
import sys

# --- CẤU HÌNH HỆ THỐNG ---
WIDTH, HEIGHT = 600, 400
GRID_SIZE = 20
FPS = 60 # Tốc độ quét màn hình và bàn phím (cao để nhạy)
MOVE_DELAY = 150 # Độ trễ di chuyển của rắn (ms) - Tăng số này để rắn đi chậm hơn

# Màu sắc (RGB)
COLOR_BLACK = (20, 20, 20)
COLOR_WHITE = (255, 255, 255)
COLOR_SNAKE = (50, 205, 50)
COLOR_FOOD = (255, 69, 0)

class SnakeGame:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Snake Game: Pygame + NumPy + OpenCV")
        self.clock = pygame.time.Clock()
        
        self.last_move_time = 0
        self.reset_game()

    def reset_game(self):
        # Khởi tạo rắn bằng danh sách tọa độ
        self.snake = [(100, 100), (80, 100), (60, 100)]
        self.direction = pygame.K_RIGHT
        self.next_direction = pygame.K_RIGHT
        self.score = 0
        self.spawn_food()

    def spawn_food(self):
        while True:
            self.food = (random.randint(0, (WIDTH - GRID_SIZE) // GRID_SIZE) * GRID_SIZE,
                         random.randint(0, (HEIGHT - GRID_SIZE) // GRID_SIZE) * GRID_SIZE)
            if self.food not in self.snake:
                break

    def show_game_over(self):
        """Sử dụng OpenCV và NumPy để tạo màn hình Game Over"""
        # 1. Tạo một khung hình đen bằng NumPy
        canvas = np.zeros((HEIGHT, WIDTH, 3), dtype=np.uint8)
        
        # 2. Vẽ chữ bằng OpenCV
        msg1 = f"GAME OVER! Score: {self.score}"
        msg2 = "Press R to Restart or Q to Quit"
        
        cv2.putText(canvas, msg1, (WIDTH // 6, HEIGHT // 2), 
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
        cv2.putText(canvas, msg2, (WIDTH // 8, HEIGHT // 2 + 50), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 1)

        # 3. Chuyển đổi BGR (OpenCV) -> RGB (Pygame)
        canvas = cv2.cvtColor(canvas, cv2.COLOR_BGR2RGB)
        
        # 4. Chuyển NumPy array thành Pygame Surface
        # transpose để khớp hệ tọa độ (width, height) của Pygame
        overlay = pygame.surfarray.make_surface(np.transpose(canvas, (1, 0, 2)))
        
        self.screen.blit(overlay, (0, 0))
        pygame.display.flip()

        # Chờ lệnh từ người dùng
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r:
                        self.reset_game()
                        return
                    if event.key == pygame.K_q:
                        pygame.quit(); sys.exit()

    def run(self):
        while True:
            # 1. QUÉT SỰ KIỆN (60 lần/giây - Cực nhạy)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                if event.type == pygame.KEYDOWN:
                    # Cập nhật hướng dự kiến (ngăn quay đầu 180 độ)
                    if event.key == pygame.K_UP and self.direction != pygame.K_DOWN:
                        self.next_direction = pygame.K_UP
                    elif event.key == pygame.K_DOWN and self.direction != pygame.K_UP:
                        self.next_direction = pygame.K_DOWN
                    elif event.key == pygame.K_LEFT and self.direction != pygame.K_RIGHT:
                        self.next_direction = pygame.K_LEFT
                    elif event.key == pygame.K_RIGHT and self.direction != pygame.K_LEFT:
                        self.next_direction = pygame.K_RIGHT

            # 2. CẬP NHẬT LOGIC THEO THỜI GIAN (Rắn đi chậm)
            current_time = pygame.time.get_ticks()
            if current_time - self.last_move_time > MOVE_DELAY:
                self.direction = self.next_direction
                head_x, head_y = self.snake[0]

                if self.direction == pygame.K_UP: head_y -= GRID_SIZE
                elif self.direction == pygame.K_DOWN: head_y += GRID_SIZE
                elif self.direction == pygame.K_LEFT: head_x -= GRID_SIZE
                elif self.direction == pygame.K_RIGHT: head_x += GRID_SIZE

                new_head = (head_x, head_y)

                # Kiểm tra va chạm tường hoặc thân
                if (head_x < 0 or head_x >= WIDTH or 
                    head_y < 0 or head_y >= HEIGHT or 
                    new_head in self.snake):
                    self.show_game_over()
                    self.last_move_time = pygame.time.get_ticks()
                    continue

                self.snake.insert(0, new_head)

                # Kiểm tra ăn mồi
                if new_head == self.food:
                    self.score += 1
                    self.spawn_food()
                else:
                    self.snake.pop()

                self.last_move_time = current_time

            # 3. VẼ ĐỒ HỌA
            self.screen.fill(COLOR_BLACK)
            
            # Vẽ thức ăn
            pygame.draw.rect(self.screen, COLOR_FOOD, (self.food[0], self.food[1], GRID_SIZE-1, GRID_SIZE-1))

            # Vẽ rắn (Duyệt danh sách tọa độ)
            for i, segment in enumerate(self.snake):
                # Đốt đầu vẽ màu nhạt hơn một chút để phân biệt
                color = (0, 255, 127) if i == 0 else COLOR_SNAKE
                pygame.draw.rect(self.screen, color, (segment[0], segment[1], GRID_SIZE-1, GRID_SIZE-1))

            pygame.display.flip()
            self.clock.tick(FPS)

if __name__ == "__main__":
    game = SnakeGame()
    game.run()