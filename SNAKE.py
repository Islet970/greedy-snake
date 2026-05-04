import pygame
import random
import sys
import os

# 颜色常量
WHITE = (255, 247, 247)
BLACK = (13, 17, 23)
RED = (133, 24, 24)
GREEN = (10, 64, 3)
BLUE = (11, 54, 100)

# 游戏配置
WIDTH = 800
HEIGHT = 600
BLOCK_SIZE = 25
INITIAL_SPEED = 8

# 食物配置
FOOD_TYPES = {
    "apple": {"score": 13},
    "seeds": {"score": 8},
    "grape": {"score": 20},
    "blueberry": {"score": 19},
    "cherry": {"score": 10},
    "lichee": {"score": 15},
    "lemon": {"score": 17},
    "watermelon": {"score": 18}
}


class SnakeGame:
    def __init__(self):
        pygame.init()
        pygame.freetype.init()

        # 1. 加载图片并转换为 Surface
        icon_surface = pygame.image.load("PICTURE/snakegame.png")  # 推荐使用带透明通道的PNG
        # 2. 设置窗口图标
        pygame.display.set_icon(icon_surface)
        # 创建窗口（必须在 set_icon 之后）


        # 高清渲染设置
        self.scale_factor = 2  # 2倍超采样
        self.hd_size = (WIDTH * self.scale_factor, HEIGHT * self.scale_factor)

        # 创建显示Surface和高清渲染Surface
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.SCALED)
        self.hd_surface = pygame.Surface(self.hd_size, pygame.SRCALPHA)

        pygame.display.set_caption("贪吃蛇游戏-喵喵制作-喵~")
        self.clock = pygame.time.Clock()

        # 加载高清图片
        self.head_img = self.load_and_scale_img("PICTURE/cat.png", BLOCK_SIZE)
        self.body_img = self.load_and_scale_img("PICTURE/blue_square.png", BLOCK_SIZE)

        # 初始化食物图片
        self.food_images = self.load_food_images()

        # 高清字体
        self.main_font = pygame.freetype.Font(None, 24 * self.scale_factor)
        self.title_font = pygame.freetype.Font(None, 48 * self.scale_factor)

        self.reset_game()
        self.game_state = "start_menu"
        self.last_direction = 'RIGHT'

    def load_food_images(self):
        """加载所有食物图片到字典"""
        images = {}
        for food_type in FOOD_TYPES:
            img_path = f"PICTURE/{food_type}.png"
            img = pygame.image.load(img_path).convert_alpha()
            img = pygame.transform.smoothscale(
                img,
                (BLOCK_SIZE * self.scale_factor, BLOCK_SIZE * self.scale_factor)
            )
            images[food_type] = img
        return images

    def load_and_scale_img(self, path, size):
        """加载并高质量缩放图片"""
        img_path = os.path.join(os.path.dirname(__file__), path)
        img = pygame.image.load(img_path).convert_alpha()
        return pygame.transform.smoothscale(
            img,
            (int(size * self.scale_factor), int(size * self.scale_factor))
        )


    def reset_game(self):
        """重置游戏状态"""
        self.snake = [(WIDTH // 2 * self.scale_factor, HEIGHT // 2 * self.scale_factor)]
        self.direction = 'RIGHT'
        self.last_direction = 'RIGHT'
        self.food = self.generate_food()  # 现在返回字典而不是位置
        self.score = 0
        self.game_over = False
        self.speed = INITIAL_SPEED

    def generate_food(self):
        """生成随机食物"""
        all_positions = [(x, y)
                         for x in range(0, WIDTH * self.scale_factor, BLOCK_SIZE * self.scale_factor)
                         for y in range(0, HEIGHT * self.scale_factor, BLOCK_SIZE * self.scale_factor)]
        possible_positions = [pos for pos in all_positions if pos not in self.snake]

        if not possible_positions:
            return None

        food_type = random.choice(list(FOOD_TYPES.keys()))
        return {
            "pos": random.choice(possible_positions),
            "type": food_type,
            "image": self.food_images[food_type],
            "score": FOOD_TYPES[food_type]["score"]
        }

    def move_snake(self):
        """移动蛇体"""
        head_x, head_y = self.snake[0]

        # 计算新头部位置
        move_dict = {
            'UP': (head_x, head_y - BLOCK_SIZE * self.scale_factor),
            'DOWN': (head_x, head_y + BLOCK_SIZE * self.scale_factor),
            'LEFT': (head_x - BLOCK_SIZE * self.scale_factor, head_y),
            'RIGHT': (head_x + BLOCK_SIZE * self.scale_factor, head_y)
        }
        new_head = move_dict.get(self.direction, move_dict['RIGHT'])
        self.last_direction = self.direction

        # 检查碰撞和吃食物
        self.snake.insert(0, new_head)
        if self.food and new_head == self.food["pos"]:
            self.score += self.food["score"]
            self.speed = min(15, self.speed + 0.2)
            self.food = self.generate_food()
        else:
            self.snake.pop()

    def check_collision(self):
        """碰撞检测"""
        head = self.snake[0]

        # 边界检测（考虑缩放因子）
        if (head[0] < 0 or head[0] >= WIDTH * self.scale_factor or
                head[1] < 0 or head[1] >= HEIGHT * self.scale_factor):
            return True

        return head in self.snake[1:]

    def load_font_with_fallback(self, preferred_fonts, size):
        """尝试加载首选字体，失败时回退到系统字体"""
        for font_path in preferred_fonts:
            try:
                if os.path.exists(font_path):
                    return pygame.freetype.Font(font_path, size)
            except:
                continue
        return pygame.freetype.SysFont(None, size)

    def draw_objects(self):
        """在高清Surface上绘制所有元素"""
        self.hd_surface.fill(WHITE)

        # 绘制蛇身
        for idx, pos in enumerate(self.snake):
            if idx == 0:  # 蛇头
                rotated_head = self.rotate_head_img(self.direction)
                self.hd_surface.blit(rotated_head, pos)
            else:  # 蛇身
                self.hd_surface.blit(self.body_img, pos)

        # 绘制食物
        if self.food:
            self.hd_surface.blit(self.food["image"], self.food["pos"])

        # 绘制分数（抗锯齿文字）
        food_name = self.food["type"].capitalize() if self.food else "None"
        score_text = f'Score: {self.score} | Food: {food_name} (+{self.food["score"] if self.food else 0})'
        text_surface, text_rect = self.main_font.render(
            score_text,
            BLACK,
            size=24 * self.scale_factor
        )
        self.hd_surface.blit(text_surface, (20 * self.scale_factor, 20 * self.scale_factor))



        # 状态提示
        if self.game_state == "paused":
            self.draw_centered_text("PAUSED (SPACE to resume)", BLUE)
        elif self.game_state == "start_menu":
            self.draw_centered_text("Press SPACE to Start", GREEN)
            font = pygame.freetype.Font(None, 15* self.scale_factor)  # 使用freetype保持一致性
            text_items = [
                ("↑:UP", (20 * self.scale_factor, 450 * self.scale_factor)),
                ("↓:DOWN", (80 * self.scale_factor, 450 * self.scale_factor)),
                ("←:LEFT", (20 * self.scale_factor, 475 * self.scale_factor)),
                ("→:RIGHT", (80 * self.scale_factor, 475 * self.scale_factor)),
                ("SPACE:start/pause", (20 * self.scale_factor, 500 * self.scale_factor)),
                ("R:Restart", (20 * self.scale_factor, 525 * self.scale_factor))
            ]

            for text, pos in text_items:
                text_surface, _ = font.render(text, BLUE)
                self.hd_surface.blit(text_surface, pos)

        elif self.game_over:
            self.draw_centered_text("GAME OVER (R to restart)", RED)

        # 缩放回显示尺寸
        scaled_surface = pygame.transform.smoothscale(self.hd_surface, (WIDTH, HEIGHT))
        self.screen.blit(scaled_surface, (0, 0))
        pygame.display.flip()

    def rotate_head_img(self, direction):
        """高质量旋转蛇头图片"""
        angle_map = {'UP': 0, 'DOWN': 180, 'LEFT': 90, 'RIGHT': 270}
        angle = angle_map.get(direction, 0)
        return pygame.transform.rotozoom(self.head_img, angle, 1.0)

    def draw_centered_text(self, text, color):
        """绘制居中文字"""
        text_surface, text_rect = self.title_font.render(
            text,
            color,
            size=48 * self.scale_factor
        )
        text_rect.center = (self.hd_size[0] // 2, 100 * self.scale_factor)
        self.hd_surface.blit(text_surface, text_rect)

    def handle_input(self):
        """处理输入事件"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:  # 重启游戏
                    self.reset_game()
                    self.game_state = "playing"
                elif event.key == pygame.K_SPACE and self.game_state != "game_over":
                    # 空格键切换开始/暂停
                    if self.game_state == "start_menu":
                        self.game_state = "playing"
                    elif self.game_state == "playing":
                        self.game_state = "paused"
                    elif self.game_state == "paused":
                        self.game_state = "playing"

                # 方向控制（限制不能180度转弯）
                if self.game_state == "playing" and not self.game_over:
                    direction_changes = {
                        pygame.K_UP: ('UP', 'DOWN'),
                        pygame.K_DOWN: ('DOWN', 'UP'),
                        pygame.K_LEFT: ('LEFT', 'RIGHT'),
                        pygame.K_RIGHT: ('RIGHT', 'LEFT')
                    }

                    for key, (new_dir, opposite) in direction_changes.items():
                        if event.key == key and self.last_direction != opposite:
                            self.direction = new_dir

    def run_game(self):
        """主游戏循环"""
        while True:
            self.handle_input()

            if self.game_state == "playing" and not self.game_over:
                self.move_snake()
                self.game_over = self.check_collision()

            self.draw_objects()
            self.clock.tick(self.speed)


if __name__ == "__main__":
    game = SnakeGame()
    game.run_game()
