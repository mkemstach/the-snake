import random

import pygame as pg

GRID_SIZE = 20
GRID_WIDTH = 32
GRID_HEIGHT = 24
SCREEN_WIDTH = GRID_WIDTH * GRID_SIZE
SCREEN_HEIGHT = GRID_HEIGHT * GRID_SIZE
FPS = 12

START_POSITION = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)

WHITE_COLOR = (255, 255, 255)
BOARD_BACKGROUND_COLOR = (0, 0, 0)
APPLE_COLOR = (176, 0, 0)
SNAKE_COLOR = (0, 100, 0)

UP = (0, -GRID_SIZE)
DOWN = (0, GRID_SIZE)
LEFT = (-GRID_SIZE, 0)
RIGHT = (GRID_SIZE, 0)

DIRECTIONS = [UP, DOWN, LEFT, RIGHT]

KEYS_TO_DIRECTIONS = {
    pg.K_UP: UP,
    pg.K_DOWN: DOWN,
    pg.K_LEFT: LEFT,
    pg.K_RIGHT: RIGHT,
    pg.K_w: UP,
    pg.K_s: DOWN,
    pg.K_a: LEFT,
    pg.K_d: RIGHT,
}

pg.init()
screen = pg.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pg.display.set_caption('Змейка')
clock = pg.time.Clock()


def get_random_position():
    """Возвращает случайную позицию на игровом поле в координатах сетки."""
    return (
        random.randint(0, GRID_WIDTH - 1) * GRID_SIZE,
        random.randint(0, GRID_HEIGHT - 1) * GRID_SIZE,
    )


class GameObject:
    """Базовый класс игрового объекта."""

    def __init__(
        self,
        position=START_POSITION,
        body_color=WHITE_COLOR,
    ):
        """Инициализирует объект с заданной позицией и цветом."""
        self.position = position
        self.body_color = body_color

    def draw_cell(self, position, color=None):
        """Отрисовывает одну ячейку поля заданным цветом.

        Если цвет не указан, используется цвет объекта (self.body_color).
        """
        rect = pg.Rect(position, (GRID_SIZE, GRID_SIZE))
        pg.draw.rect(screen, color or self.body_color, rect)

    def draw(self, surface):
        """Отрисовка объекта на поверхности.

        Базовый метод не выполняет отрисовку — переопределяется в наследниках.
        """


class Apple(GameObject):
    """Класс яблока — объекта, который змейка должна съесть."""

    def __init__(
        self,
        occupied_positions=(),
        body_color=APPLE_COLOR,
    ):
        """Инициализирует яблоко и размещает его на свободной точке поля."""
        super().__init__((0, 0), body_color)
        self.randomize_position(occupied_positions)

    def randomize_position(self, snake_positions=()):
        """Размещает яблоко в случайной свободной точке поля.

        Позиция выбирается так, чтобы она не совпадала
        ни с одной из позиций змейки.
        """
        self.position = get_random_position()
        while self.position in snake_positions:
            self.position = get_random_position()

    def draw(self, surface):
        """Отрисовывает яблоко на поверхности."""
        self.draw_cell(self.position)


class Snake(GameObject):
    """Класс змейки — основного игрового объекта, которым управляет игрок."""

    def __init__(
        self,
        position=START_POSITION,
        body_color=SNAKE_COLOR,
    ):
        """Инициализирует змейку в заданной позиции."""
        super().__init__(position, body_color)
        self.positions = [self.position]
        self.last = None
        self.direction = RIGHT

    def get_head_position(self):
        """Возвращает текущую позицию головы змейки."""
        return self.positions[0]

    def update_direction(self, direction):
        """Обновляет направление движения змейки.

        Запрещает разворот на 180 градусов,
        чтобы змейка не врезалась в себя.
        """
        if not direction:
            return

        current_dx, current_dy = self.direction
        new_dx, new_dy = direction

        # Если направления противоположны — не меняем направление
        if current_dx + new_dx == 0 and current_dy + new_dy == 0:
            return

        self.direction = direction

    def move(self):
        """Выполняет один шаг движения змейки.

        Добавляет новую голову в направлении движения, а ушедший хвост
        сохраняет в self.last для возможного роста и затирания клетки.
        """
        head_x, head_y = self.get_head_position()
        dx, dy = self.direction
        new_head = (
            (head_x + dx) % SCREEN_WIDTH,
            (head_y + dy) % SCREEN_HEIGHT,
        )

        self.positions.insert(0, new_head)
        self.last = self.positions.pop()

    def grow(self):
        """Увеличивает длину змейки на один сегмент.

        Возвращает сохранённый в self.last сегмент обратно в список позиций.
        Вызывается, когда змейка съедает яблоко.
        """
        if self.last is not None:
            self.positions.append(self.last)
            self.last = None

    def reset(self):
        """Сбрасывает состояние змейки в начальное.

        Змейка возрождается в стартовой позиции из одного сегмента
        и двигается в случайном направлении.
        """
        self.positions = [self.position]
        self.last = None
        self.direction = random.choice(DIRECTIONS)

    def draw(self, surface):
        """Отрисовывает голову змейки и затирает клетку бывшего хвоста.

        Полная перерисовка не требуется: за один ход меняются только
        две клетки — новая голова и освободившийся хвост.
        """
        self.draw_cell(self.get_head_position())
        if self.last is not None:
            self.draw_cell(self.last, BOARD_BACKGROUND_COLOR)


def handle_keys(game_object):
    """Обрабатывает события нажатия клавиш для управления змейкой."""
    for event in pg.event.get():
        if event.type == pg.QUIT:
            pg.quit()
            raise SystemExit
        elif event.type == pg.KEYDOWN:
            direction = KEYS_TO_DIRECTIONS.get(event.key)
            if direction:
                game_object.update_direction(direction)


def handle_apple_collision(snake, apple):
    """Проверяет и обрабатывает столкновение змейки с яблоком.

    Если голова змейки совпадает с позицией яблока, змейка растёт,
    а яблоко перемещается в новую случайную свободную точку.
    """
    if snake.get_head_position() == apple.position:
        snake.grow()
        apple.randomize_position(snake.positions)


def handle_self_collision(snake, apple):
    """Проверяет и обрабатывает столкновение змейки с собственным телом.

    Если голова змейки попадает на любой из её сегментов, змейка сбрасывается
    в начальное состояние, а яблоко переставляется на свободную клетку.

    Returns:
        bool: True, если произошёл сброс змейки.
    """
    if snake.get_head_position() in snake.positions[1:]:
        snake.reset()
        apple.randomize_position(snake.positions)
        return True
    return False


def main():
    """Основной игровой цикл."""
    snake = Snake()
    apple = Apple(occupied_positions=snake.positions)
    # Начальная заливка фоном — один раз, перед стартом игры
    screen.fill(BOARD_BACKGROUND_COLOR)
    while True:
        handle_keys(snake)
        snake.move()
        handle_apple_collision(snake, apple)
        if handle_self_collision(snake, apple):
            # Полная очистка нужна только после сброса:
            # на экране осталось тело проигравшей змейки
            screen.fill(BOARD_BACKGROUND_COLOR)
        apple.draw(screen)
        snake.draw(screen)
        pg.display.update()
        clock.tick(FPS)


if __name__ == '__main__':
    main()
