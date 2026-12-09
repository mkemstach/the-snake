import random

import pygame

GRID_SIZE = 20
GRID_WIDTH = 32
GRID_HEIGHT = 24
SCREEN_WIDTH = GRID_WIDTH * GRID_SIZE
SCREEN_HEIGHT = GRID_HEIGHT * GRID_SIZE
FPS = 12

BOARD_BACKGROUND_COLOR = (0, 0, 0)
APPLE_COLOR = (176, 0, 0)
SNAKE_COLOR = (0, 100, 0)

UP = (0, -GRID_SIZE)
DOWN = (0, GRID_SIZE)
LEFT = (-GRID_SIZE, 0)
RIGHT = (GRID_SIZE, 0)

KEYS_TO_DIRECTIONS = {
    pygame.K_UP: UP,
    pygame.K_DOWN: DOWN,
    pygame.K_LEFT: LEFT,
    pygame.K_RIGHT: RIGHT,
    pygame.K_w: UP,
    pygame.K_s: DOWN,
    pygame.K_a: LEFT,
    pygame.K_d: RIGHT,
}

START_POSITION = (GRID_WIDTH // 2 * GRID_SIZE, GRID_HEIGHT // 2 * GRID_SIZE)


class GameObject:
    '''Базовый класс игровых объектов.'''

    def __init__(self):
        '''Создаёт объект с нулевой позицией.'''
        self.position = (0, 0)
        self.body_color = None

    @property
    def rect(self):
        '''Прямоугольник объекта в координатах экрана.'''
        return pygame.Rect(self.position, (GRID_SIZE, GRID_SIZE))

    def draw(self, surface):
        '''Рисует объект на поверхности.

        Базовая реализация не определена: каждый наследник
        рисует себя по-своему.
        '''
        raise NotImplementedError(
            'Метод draw должен быть переопределён в наследнике.'
        )


class Snake(GameObject):
    '''Змейка: хранит сегменты, направление движения и умеет расти.'''

    def __init__(self):
        '''Создаёт змейку из одного сегмента в центре поля.'''
        super().__init__()
        self.positions = [START_POSITION]
        self.length = 1
        self.direction = RIGHT
        self.next_direction = None
        self.body_color = SNAKE_COLOR
        self.last = None

    def get_head_position(self):
        '''Возвращает координаты головы змейки.'''
        return self.positions[0]

    def update_direction(self, new_direction):
        '''Меняет направление движения.

        Мгновенный разворот назад запрещён: игрок может повернуть
        только вбок или в ту же сторону.
        '''
        opposite = (self.direction[0] * -1, self.direction[1] * -1)
        if new_direction != opposite:
            self.next_direction = new_direction

    def move(self):
        '''Делает шаг и обновляет список сегментов.

        При выходе за границу поля змейка появляется с другой стороны.
        Перед удалением хвостового сегмента его координаты сохраняются
        в атрибуте last.
        '''
        if self.next_direction:
            self.direction = self.next_direction
            self.next_direction = None
        head = self.get_head_position()
        new_head = (
            (head[0] + self.direction[0]) % SCREEN_WIDTH,
            (head[1] + self.direction[1]) % SCREEN_HEIGHT,
        )
        self.positions.insert(0, new_head)
        self.last = self.positions[-1]
        if len(self.positions) > self.length:
            self.positions.pop()

    def reset(self):
        '''Сбрасывает змейку в исходное состояние.

        Длина снова равна 1, змейка стоит в центре поля,
        направление движения выбирается случайно.
        '''
        self.positions = [START_POSITION]
        self.length = 1
        self.direction = random.choice([UP, DOWN, LEFT, RIGHT])
        self.next_direction = None
        self.last = None

    def draw(self, surface):
        '''Рисует все сегменты и затирает клетку, с которой уполз хвост.'''
        for position in self.positions:
            rect = pygame.Rect(position, (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(surface, self.body_color, rect)
        if self.last:
            last_rect = pygame.Rect(self.last, (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(surface, BOARD_BACKGROUND_COLOR, last_rect)


class Apple(GameObject):
    '''Яблоко: хранит свою позицию на игровом поле.'''

    def __init__(self, snake_positions=None):
        '''Создаёт яблоко в случайной клетке поля.'''
        super().__init__()
        self.body_color = APPLE_COLOR
        self.randomize_position(snake_positions)

    def randomize_position(self, snake_positions=None):
        '''Ставит яблоко в случайную клетку игрового поля.'''
        for _ in range(1000):
            self.position = (
                random.randint(0, GRID_WIDTH - 1) * GRID_SIZE,
                random.randint(0, GRID_HEIGHT - 1) * GRID_SIZE,
            )
            if not snake_positions or self.position not in snake_positions:
                return
        self.position = (0, 0)

    def draw(self, surface):
        '''Рисует яблоко как квадрат размером в одну клетку.'''
        pygame.draw.rect(surface, self.body_color, self.rect)


def handle_keys(snake):
    '''Обрабатывает нажатия клавиш: задаёт next_direction змейки.'''
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            return False
        if event.type == pygame.KEYDOWN:
            direction = KEYS_TO_DIRECTIONS.get(event.key)
            if direction:
                snake.update_direction(direction)
    return True


def main():
    '''Запускает игровой цикл: события, логика, отрисовка.'''
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption('Змейка')
    clock = pygame.time.Clock()

    snake = Snake()
    apple = Apple(snake.positions)

    while True:
        if not handle_keys(snake):
            break

        snake.move()
        head_pos = snake.get_head_position()

        # Проверка поедания яблока
        if head_pos == apple.position:
            snake.length += 1
            apple.randomize_position(snake.positions)

        # Проверка столкновения с телом
        if head_pos in snake.positions[1:]:
            snake.reset()
            apple.randomize_position(snake.positions)

        screen.fill(BOARD_BACKGROUND_COLOR)
        apple.draw(screen)
        snake.draw(screen)
        pygame.display.update()
        clock.tick(FPS)

    pygame.quit()


if __name__ == '__main__':
    main()
