import pygame
import random
import json
import os

# --- 基础配置 ---
SCREEN_WIDTH, SCREEN_HEIGHT = 600, 400
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE

# 颜色定义
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
DARK_GREEN = (0, 155, 0)
RED = (255, 0, 0)
GRAY = (200, 200, 200)
YELLOW = (255, 255, 0)

# 方向定义
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

class SnakeGame:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("高级贪吃蛇 - 动态难度与多模式")
        self.clock = pygame.time.Clock()
        # 直接加载字体文件：SysFont 在部分 Windows 注册表上会崩溃
        font_dir = os.path.join(os.environ.get('WINDIR', 'C:\\Windows'), 'Fonts')
        font_candidates = ('msyh.ttc', 'simhei.ttf', 'simsun.ttc')
        font_path = next((os.path.join(font_dir, name) for name in font_candidates
                          if os.path.isfile(os.path.join(font_dir, name))), None)
        self.font = pygame.font.Font(font_path, 24)
        self.small_font = pygame.font.Font(font_path, 18)
        
        # 游戏状态
        self.running = True
        self.game_over = False
        self.pass_wall = False # 创新点1：穿墙模式开关
        
        # 本地最高分
        self.high_score_file = "highscore.json"
        self.high_score = self.load_high_score()
        
        self.reset()

    def load_high_score(self):
        """读取本地最高分（创新点2：数据持久化）"""
        if os.path.exists(self.high_score_file):
            try:
                with open(self.high_score_file, 'r') as f:
                    return json.load(f).get('high_score', 0)
            except:
                return 0
        return 0

    def save_high_score(self):
        """保存最高分"""
        with open(self.high_score_file, 'w') as f:
            json.dump({'high_score': self.high_score}, f)

    def reset(self):
        """重置游戏数据"""
        self.game_over = False
        # 蛇的初始位置和长度
        self.snake = [(GRID_WIDTH // 2, GRID_HEIGHT // 2)]
        self.direction = RIGHT
        self.next_direction = RIGHT
        self.food = self.generate_food()
        self.score = 0
        # 创新点3：动态难度（初始帧率为8，吃10个食物加1帧）
        self.base_speed = 8
        self.current_speed = self.base_speed

    def generate_food(self):
        """随机生成食物，且不能生成在蛇身上"""
        while True:
            food = (random.randint(0, GRID_WIDTH - 1), random.randint(0, GRID_HEIGHT - 1))
            if food not in self.snake:
                return food

    def handle_events(self):
        """处理用户输入"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_r, pygame.K_RETURN, pygame.K_KP_ENTER): # 随时重开
                    self.reset()
                elif self.game_over:
                    if event.key == pygame.K_q: # 游戏结束按 Q 退出
                        self.running = False
                else:
                    # 控制方向，防止180度掉头
                    if event.key == pygame.K_UP and self.direction != DOWN:
                        self.next_direction = UP
                    elif event.key == pygame.K_DOWN and self.direction != UP:
                        self.next_direction = DOWN
                    elif event.key == pygame.K_LEFT and self.direction != RIGHT:
                        self.next_direction = LEFT
                    elif event.key == pygame.K_RIGHT and self.direction != LEFT:
                        self.next_direction = RIGHT
                    elif event.key == pygame.K_SPACE: # 创新点1：空格切换模式
                        self.pass_wall = not self.pass_wall
            elif event.type == pygame.MOUSEBUTTONDOWN and self.game_over:
                self.reset() # 游戏结束后点击鼠标也能重开

    def update(self):
        """核心算法：更新游戏逻辑"""
        if self.game_over:
            return

        # 更新方向
        self.direction = self.next_direction
        head_x, head_y = self.snake[0]
        new_head = (head_x + self.direction[0], head_y + self.direction[1])

        # 处理边界碰撞（穿墙或死亡）
        if self.pass_wall:
            # 创新点1：穿墙模式
            new_head = (new_head[0] % GRID_WIDTH, new_head[1] % GRID_HEIGHT)
        else:
            # 实心模式
            if not (0 <= new_head[0] < GRID_WIDTH and 0 <= new_head[1] < GRID_HEIGHT):
                self.trigger_game_over()
                return

        # 检查是否撞到自己
        if new_head in self.snake[:-1]:
            self.trigger_game_over()
            return

        # 移动蛇
        self.snake.insert(0, new_head)
        
        # 检查是否吃到食物
        if new_head == self.food:
            self.score += 10
            self.food = self.generate_food()
            # 动态难度：每吃50分增加一帧速度
            self.current_speed = self.base_speed + (self.score // 50)
        else:
            self.snake.pop() # 没吃到食物，尾巴缩进

    def trigger_game_over(self):
        self.game_over = True
        if self.score > self.high_score:
            self.high_score = self.score
            self.save_high_score()

    def draw_grid(self):
        """绘制背景网格"""
        for x in range(0, SCREEN_WIDTH, GRID_SIZE):
            pygame.draw.line(self.screen, GRAY, (x, 0), (x, SCREEN_HEIGHT))
        for y in range(0, SCREEN_HEIGHT, GRID_SIZE):
            pygame.draw.line(self.screen, GRAY, (0, y), (SCREEN_WIDTH, y))

    def draw(self):
        """渲染画面"""
        self.screen.fill(BLACK)
        self.draw_grid()

        # 绘制食物
        food_rect = pygame.Rect(self.food[0] * GRID_SIZE, self.food[1] * GRID_SIZE, GRID_SIZE, GRID_SIZE)
        pygame.draw.rect(self.screen, RED, food_rect)

        # 绘制蛇
        for i, segment in enumerate(self.snake):
            color = GREEN if i == 0 else DARK_GREEN # 蛇头颜色深一点
            rect = pygame.Rect(segment[0] * GRID_SIZE, segment[1] * GRID_SIZE, GRID_SIZE, GRID_SIZE)
            pygame.draw.rect(self.screen, color, rect)
            pygame.draw.rect(self.screen, BLACK, rect, 1) # 加上黑边，立体感

        # 绘制计分板和状态
        score_text = self.font.render(f"得分: {self.score}", True, WHITE)
        high_score_text = self.font.render(f"最高分: {self.high_score}", True, YELLOW)
        mode_text = self.small_font.render(f"模式: {'穿墙' if self.pass_wall else '实心'} (按空格切换)", True, WHITE)
        
        self.screen.blit(score_text, (10, 10))
        self.screen.blit(high_score_text, (10, 40))
        self.screen.blit(mode_text, (SCREEN_WIDTH - 200, 10))

        # 游戏结束画面
        if self.game_over:
            over_text = self.font.render("游戏结束！", True, RED)
            hint_text = self.small_font.render("按 R / 回车 或点击鼠标重新开始，按 Q 退出", True, WHITE)
            self.screen.blit(over_text, (SCREEN_WIDTH // 2 - 60, SCREEN_HEIGHT // 2 - 40))
            self.screen.blit(hint_text, (SCREEN_WIDTH // 2 - 190, SCREEN_HEIGHT // 2))

        pygame.display.flip()

    def run(self):
        """游戏主循环"""
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(self.current_speed) # 动态控制速度
        pygame.quit()

if __name__ == "__main__":
    game = SnakeGame()
    game.run()