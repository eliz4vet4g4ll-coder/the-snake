from random import choice

import pygame

# Константы для размеров поля и сетки:
SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE

# Центр игрового поля:
SCREEN_CENTER = (
    (GRID_WIDTH // 2) * GRID_SIZE,
    (GRID_HEIGHT // 2) * GRID_SIZE,
)

# Все ячейки игрового поля:
ALL_CELLS = set(
    (x * GRID_SIZE, y * GRID_SIZE)
    for x in range(GRID_WIDTH)
    for y in range(GRID_HEIGHT)
)

# Направления движения:
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

# Новое направление по паре (клавиша, текущее направление):
TURNS = {
    (pygame.K_UP, LEFT): UP,
    (pygame.K_UP, RIGHT): UP,
    (pygame.K_DOWN, LEFT): DOWN,
    (pygame.K_DOWN, RIGHT): DOWN,
    (pygame.K_LEFT, UP): LEFT,
    (pygame.K_LEFT, DOWN): LEFT,
    (pygame.K_RIGHT, UP): RIGHT,
    (pygame.K_RIGHT, DOWN): RIGHT,
}

# Самоукус возможен только начиная с пятого сегмента:
MIN_BITE_INDEX = 4

# Цвет фона - черный:
BOARD_BACKGROUND_COLOR = (0, 0, 0)

# Цвет границы ячейки
BORDER_COLOR = (93, 216, 228)

# Цвет яблока
APPLE_COLOR = (255, 0, 0)

# Цвет змейки
SNAKE_COLOR = (0, 255, 0)

# Скорость движения змейки:
SPEED = 20

# Шаблон заголовка окна:
CAPTION = 'Змейка | Рекорд: {record} | ESC - выход'

# Настройка игрового окна:
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)

# Заголовок окна игрового поля:
pygame.display.set_caption(CAPTION.format(record=1))

# Настройка времени:
clock = pygame.time.Clock()


class GameObject:
    """Базовый класс для всех игровых объектов."""

    def __init__(self, body_color=None):
        """Инициализирует позицию (центр поля) и цвет объекта."""
        self.position = SCREEN_CENTER
        self.body_color = body_color

    def draw_cell(self, position, color=None, border_color=BORDER_COLOR):
        """Закрашивает одну ячейку поля заданным цветом.

        Если border_color равен None, рамка ячейки не рисуется.
        """
        rect = pygame.Rect(position, (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, color or self.body_color, rect)
        if border_color:
            pygame.draw.rect(screen, border_color, rect, 1)

    def draw(self):
        """Отрисовывает объект. Переопределяется в дочерних классах."""
        pass


class Apple(GameObject):
    """Яблоко, которое появляется в случайной свободной ячейке поля."""

    def __init__(self, body_color=APPLE_COLOR, occupied_positions=()):
        """Задаёт цвет яблока и случайную начальную позицию."""
        super().__init__(body_color)
        self.randomize_position(occupied_positions)

    def randomize_position(self, occupied_positions=()):
        """Ставит яблоко в случайную ячейку, не занятую змейкой."""
        self.position = choice(tuple(ALL_CELLS - set(occupied_positions)))

    def draw(self):
        """Отрисовывает яблоко на игровом поле."""
        self.draw_cell(self.position)


class Snake(GameObject):
    """Змейка: список координат сегментов, движение и управление."""

    def __init__(self, body_color=SNAKE_COLOR):
        """Инициализирует змейку; при старте она движется вправо."""
        super().__init__(body_color)
        self.reset()
        self.direction = RIGHT

    def reset(self):
        """Сбрасывает змейку в начальное состояние: остаётся одна голова."""
        self.length = 1
        self.positions = [self.position]
        self.direction = choice((UP, DOWN, LEFT, RIGHT))
        self.next_direction = None
        self.last = None

    def update_direction(self):
        """Применяет новое направление движения, если оно задано."""
        if self.next_direction:
            self.direction = self.next_direction
            self.next_direction = None

    def get_head_position(self):
        """Возвращает координаты головы змейки."""
        return self.positions[0]

    def move(self):
        """Сдвигает змейку на одну ячейку в текущем направлении.

        При выходе за край поля змейка появляется с противоположной стороны.
        """
        head_x, head_y = self.get_head_position()
        dx, dy = self.direction
        self.positions.insert(0, (
            (head_x + dx * GRID_SIZE) % SCREEN_WIDTH,
            (head_y + dy * GRID_SIZE) % SCREEN_HEIGHT,
        ))
        self.last = (
            self.positions.pop() if len(self.positions) > self.length
            else None
        )

    def is_bitten(self):
        """Проверяет, столкнулась ли голова змейки с её телом."""
        return self.get_head_position() in self.positions[MIN_BITE_INDEX:]

    def draw(self):
        """Отрисовывает новую голову и затирает след хвоста.

        Остальные сегменты не меняются, поэтому их не перерисовываем.
        """
        self.draw_cell(self.get_head_position())
        if self.last:
            self.draw_cell(self.last, BOARD_BACKGROUND_COLOR, None)


def handle_keys(game_object):
    """Обрабатывает нажатия клавиш, закрытие окна и выход по ESC."""
    for event in pygame.event.get():
        if event.type == pygame.QUIT or (
            event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
        ):
            pygame.quit()
            raise SystemExit
        if event.type == pygame.KEYDOWN:
            game_object.next_direction = TURNS.get(
                (event.key, game_object.direction),
                game_object.direction,
            )


def main():
    """Запускает основной игровой цикл."""
    # Инициализация PyGame:
    pygame.init()
    snake = Snake()
    apple = Apple(occupied_positions=snake.positions)
    record = snake.length
    screen.fill(BOARD_BACKGROUND_COLOR)

    while True:
        clock.tick(SPEED)
        handle_keys(snake)
        snake.update_direction()
        snake.move()

        if snake.get_head_position() == apple.position:
            snake.length += 1
            apple.randomize_position(snake.positions)
            if snake.length > record:
                record = snake.length
                pygame.display.set_caption(CAPTION.format(record=record))
        elif snake.is_bitten():
            snake.reset()
            apple.randomize_position(snake.positions)
            screen.fill(BOARD_BACKGROUND_COLOR)

        apple.draw()
        snake.draw()
        pygame.display.update()


if __name__ == '__main__':
    main()
