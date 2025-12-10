"""Cannon, hitting targets with projectiles with power-ups.

Features:
- Basic enemies (80% spawn rate) and special enemies with power-ups (20% spawn rate)
- Power-ups: S(Spread), M(Machine gun), L(Laser), F(Bullet size), R(Rapid fire), B(Bomb)
- Score tracking and power-up status display
- Game over and restart functionality
"""

import collections.abc
import math
from random import randrange, choice
from turtle import *
from time import sleep


class vector(collections.abc.Sequence):
    """Two-dimensional vector.

    Vectors can be modified in-place.

    >>> v = vector(0, 1)
    >>> v.move(1)
    >>> v
    vector(1, 2)
    >>> v.rotate(90)
    >>> v
    vector(-2.0, 1.0)

    """

    # pylint: disable=invalid-name
    PRECISION = 6

    __slots__ = ('_x', '_y', '_hash')

    def __init__(self, x, y):
        """Initialize vector with coordinates: x, y.

        >>> v = vector(1, 2)
        >>> v.x
        1
        >>> v.y
        2

        """
        self._hash = None
        self._x = round(x, self.PRECISION)
        self._y = round(y, self.PRECISION)

    @property
    def x(self):
        """X-axis component of vector.

        >>> v = vector(1, 2)
        >>> v.x
        1
        >>> v.x = 3
        >>> v.x
        3

        """
        return self._x

    @x.setter
    def x(self, value):
        if self._hash is not None:
            raise ValueError('cannot set x after hashing')
        self._x = round(value, self.PRECISION)

    @property
    def y(self):
        """Y-axis component of vector.

        >>> v = vector(1, 2)
        >>> v.y
        2
        >>> v.y = 5
        >>> v.y
        5

        """
        return self._y

    @y.setter
    def y(self, value):
        if self._hash is not None:
            raise ValueError('cannot set y after hashing')
        self._y = round(value, self.PRECISION)

    def __hash__(self):
        """v.__hash__() -> hash(v)

        >>> v = vector(1, 2)
        >>> h = hash(v)
        >>> v.x = 2
        Traceback (most recent call last):
            ...
        ValueError: cannot set x after hashing

        """
        if self._hash is None:
            pair = (self.x, self.y)
            self._hash = hash(pair)
        return self._hash

    def __len__(self):
        """v.__len__() -> len(v)

        >>> v = vector(1, 2)
        >>> len(v)
        2

        """
        return 2

    def __getitem__(self, index):
        """v.__getitem__(v, i) -> v[i]

        >>> v = vector(3, 4)
        >>> v[0]
        3
        >>> v[1]
        4

        """
        if index == 0:
            return self.x
        elif index == 1:
            return self.y
        else:
            raise IndexError()

    def __repr__(self):
        """v.__repr__() -> repr(v)

        >>> v = vector(1, 2)
        >>> repr(v)
        'vector(1, 2)'

        """
        return f'vector({self.x}, {self.y})'

    def __eq__(self, other):
        """v.__eq__(w) -> v == w

        >>> v = vector(1, 2)
        >>> w = vector(1, 2)
        >>> v == w
        True

        """
        if isinstance(other, vector):
            return self.x == other.x and self.y == other.y
        else:
            return False

    def __ne__(self, other):
        """v.__ne__(w) -> v != w

        >>> v = vector(1, 2)
        >>> w = vector(3, 4)
        >>> v != w
        True

        """
        return not self.__eq__(other)

    def __add__(self, other):
        """v.__add__(w) -> v + w

        >>> v = vector(1, 2)
        >>> w = vector(3, 4)
        >>> v + w
        vector(4, 6)

        """
        return vector(self.x + other.x, self.y + other.y)

    def __sub__(self, other):
        """v.__sub__(w) -> v - w

        >>> v = vector(1, 2)
        >>> w = vector(3, 4)
        >>> v - w
        vector(-2, -2)

        """
        return vector(self.x - other.x, self.y - other.y)

    def __mul__(self, other):
        """v.__mul__(w) -> v * w

        >>> v = vector(1, 2)
        >>> w = vector(3, 4)
        >>> v * w
        11

        >>> v = vector(1, 2)
        >>> v * 2
        vector(2, 4)

        """
        if isinstance(other, vector):
            return self.x * other.x + self.y * other.y
        else:
            return vector(self.x * other, self.y * other)

    def __rmul__(self, other):
        """v.__rmul__(w) -> w * v

        >>> v = vector(1, 2)
        >>> 2 * v
        vector(2, 4)

        """
        return self.__mul__(other)

    def __neg__(self):
        """v.__neg__() -> -v

        >>> v = vector(1, 2)
        >>> -v
        vector(-1, -2)

        """
        return vector(-self.x, -self.y)

    def __truediv__(self, other):
        """v.__truediv__(w) -> v / w

        >>> v = vector(1, 2)
        >>> v / 2
        vector(0.5, 1.0)

        """
        return vector(self.x / other, self.y / other)

    def __mod__(self, other):
        """v.__mod__(w) -> v % w

        >>> v = vector(1, 2)
        >>> v % 2
        vector(1, 0)

        """
        return vector(self.x % other, self.y % other)

    def __abs__(self):
        """v.__abs__() -> abs(v)

        >>> v = vector(3, 4)
        >>> abs(v)
        5.0

        """
        return math.hypot(self.x, self.y)

    def move(self, other):
        """Move vector by other.

        >>> v = vector(1, 2)
        >>> w = vector(3, 4)
        >>> v.move(w)
        >>> v
        vector(4, 6)

        """
        self.x = self.x + other.x
        self.y = self.y + other.y

    def rotate(self, angle):
        """Rotate vector by angle in degrees.

        >>> v = vector(1, 0)
        >>> v.rotate(90)
        >>> v
        vector(0.0, 1.0)

        """
        radians = math.radians(angle)
        cosine = math.cos(radians)
        sine = math.sin(radians)
        x = self.x * cosine - self.y * sine
        y = self.x * sine + self.y * cosine
        self.x = x
        self.y = y

    def scale(self, x, y=None):
        """Scale vector by x and y.

        >>> v = vector(1, 2)
        >>> v.scale(2)
        >>> v
        vector(2, 4)

        >>> v = vector(1, 2)
        >>> v.scale(2, 3)
        >>> v
        vector(2, 6)

        """
        if y is None:
            y = x
        self.x = self.x * x
        self.y = self.y * y

    def dot(self, other):
        """Dot product of vector and other.

        >>> v = vector(1, 2)
        >>> w = vector(3, 4)
        >>> v.dot(w)
        11

        """
        return self.x * other.x + self.y * other.y

    def cross(self, other):
        """Cross product of vector and other.

        >>> v = vector(1, 2)
        >>> w = vector(3, 4)
        >>> v.cross(w)
        -2

        """
        return self.x * other.y - self.y * other.x

    def reflect(self, normal):
        """Reflect vector across normal.

        >>> v = vector(1, 1)
        >>> n = vector(0, 1)
        >>> v.reflect(n)
        >>> v
        vector(1, -1)

        """
        dot = self.dot(normal)
        self.x = self.x - 2 * dot * normal.x
        self.y = self.y - 2 * dot * normal.y

    def project(self, other):
        """Project vector onto other.

        >>> v = vector(1, 2)
        >>> w = vector(3, 0)
        >>> v.project(w)
        >>> v
        vector(1, 0)

        """
        dot = self.dot(other)
        other_squared = other.dot(other)
        self.x = (dot * other.x) / other_squared
        self.y = (dot * other.y) / other_squared

ball = vector(-200, -200)
speed = vector(0, 0)
targets = []
score = 0
game_over = False

# Power-up states
active_powerups = []
spread_fire = False
machine_gun = False
laser_mode = False
big_bullets = False
rapid_fire = False


def tap(x, y):
    """Respond to screen tap."""
    global ball, speed
    
    if game_over:
        return
        
    if machine_gun:
        # Machine gun: rapid fire multiple bullets
        bullet_count = 5
        spread = 0.1
        for i in range(bullet_count):
            new_ball = vector(-199, -199)
            offset = (i - bullet_count//2) * spread
            new_speed = vector(((x + 200) / 25) + offset, (y + 200) / 25)
            
            if rapid_fire:
                new_speed *= 2
                
            balls.append((new_ball, new_speed))
    elif spread_fire:
        # Spread fire: 5 shots in扇形 pattern
        base_speed_x = (x + 200) / 25
        base_speed_y = (y + 200) / 25
        
        if rapid_fire:
            base_speed_x *= 2
            base_speed_y *= 2
            
        angles = [-0.3, -0.15, 0, 0.15, 0.3]
        for angle in angles:
            new_ball = vector(-199, -199)
            new_speed = vector(base_speed_x + angle, base_speed_y)
            balls.append((new_ball, new_speed))
    else:
        # Single shot
        if not inside(ball):
            ball.x = -199
            ball.y = -199
            speed.x = (x + 200) / 25
            speed.y = (y + 200) / 25
            
            if rapid_fire:
                speed *= 2


def inside(xy):
    """Return True if xy within screen."""
    return -200 < xy.x < 200 and -200 < xy.y < 200


def restart_game():
    """Restart the game after game over."""
    global ball, speed, targets, score, game_over
    global spread_fire, machine_gun, laser_mode, big_bullets, rapid_fire, active_powerups
    
    ball = vector(-200, -200)
    speed = vector(0, 0)
    targets.clear()
    balls.clear()
    score = 0
    game_over = False
    
    # Reset power-ups
    spread_fire = False
    machine_gun = False
    laser_mode = False
    big_bullets = False
    rapid_fire = False
    active_powerups = []
    
    # Resume game loop
    move()


def handle_key_press(key):
    """Handle key presses for restarting game."""
    global game_over
    
    if game_over and key.lower() == 'r':
        restart_game()


def draw():
    """Draw ball, targets, score, and power-up status."""
    clear()

    # Draw targets
    for target in targets:
        if isinstance(target, dict):
            goto(target['pos'].x, target['pos'].y)
            dot(20, 'red')
            # Draw power-up letter
            write(target['powerup'], align='center', font=('Arial', 12, 'bold'))
        else:
            goto(target.x, target.y)
            dot(20, 'blue')

    # Draw balls
    ball_size = 25 if big_bullets else 6
    if inside(ball):
        goto(ball.x, ball.y)
        dot(ball_size, 'red')
    
    for b, s in balls:
        if inside(b):
            goto(b.x, b.y)
            dot(ball_size, 'red')

    # Draw score
    goto(-190, 180)
    write(f'Score: {score}', align='left', font=('Arial', 12, 'normal'))

    # Draw power-up status
    goto(190, 180)
    if active_powerups:
        powerup_text = '+'.join(active_powerups)
        write(powerup_text, align='right', font=('Arial', 12, 'bold'))
    else:
        write('默认', align='right', font=('Arial', 12, 'normal'))

    # Draw game over message
    if game_over:
        goto(0, 0)
        write('游戏结束！按R键重新开始', align='center', font=('Arial', 16, 'bold'))

    update()


def move():
    """Move ball and targets."""
    global score, game_over, ball, speed
    
    if game_over:
        return

    # Spawn targets
    if randrange(40) == 0:
        y = randrange(-150, 150)
        if randrange(100) < 80:
            # Basic enemy (80% chance)
            target = vector(200, y)
            targets.append(target)
        else:
            # Special enemy with power-up (20% chance)
            powerups = ['S', 'M', 'L', 'F', 'R', 'B']
            selected_powerup = choice(powerups)
            target = {
                'pos': vector(200, y),
                'powerup': selected_powerup
            }
            targets.append(target)

    # Move targets
    for i in range(len(targets) - 1, -1, -1):
        target = targets[i]
        if isinstance(target, dict):
            target['pos'].x -= 0.5
            if target['pos'].x < -200:
                del targets[i]
        else:
            target.x -= 0.5
            if target.x < -200:
                target.x = 200
                target.y = randrange(-150, 150)

    # Move main ball
    if inside(ball):
        if not laser_mode:
            speed.y -= 0.35
        ball.move(speed)

    # Move additional balls (for spread and machine gun)
    global balls
    balls_to_remove = []
    for i, (b, s) in enumerate(balls):
        if inside(b):
            if not laser_mode:
                s.y -= 0.35
            b.move(s)
        else:
            balls_to_remove.append(i)
    
    # Remove balls that are off screen (reverse order to avoid index issues)
    for i in reversed(balls_to_remove):
        del balls[i]

    # Check collisions
    dupe = targets.copy()
    targets.clear()
    ball_radius = 12 if big_bullets else 6

    for target in dupe:
        hit = False
        
        # Check collision with main ball
        if inside(ball):
            if isinstance(target, dict):
                distance = abs(target['pos'] - ball)
            else:
                distance = abs(target - ball)
            
            if distance < 13 + ball_radius:
                hit = True
        
        # Check collision with additional balls
        if not hit:
            for b, s in balls:
                if inside(b):
                    if isinstance(target, dict):
                        distance = abs(target['pos'] - b)
                    else:
                        distance = abs(target - b)
                    
                    if distance < 13 + ball_radius:
                        hit = True
                        break

        if hit:
            score += 1
            
            # Handle power-up
            if isinstance(target, dict):
                powerup = target['powerup']
                apply_powerup(powerup)
        else:
            targets.append(target)

    draw()

    # Check game over condition (enemy escaped)
    for target in targets:
        if isinstance(target, dict):
            if not inside(target['pos']):
                game_over = True
                draw()
                return
        else:
            if not inside(target):
                game_over = True
                draw()
                return

    ontimer(move, 50)


def apply_powerup(powerup):
    """Apply the selected power-up effect with stacking support."""
    global spread_fire, machine_gun, laser_mode, big_bullets, rapid_fire, active_powerups
    
    # Do NOT clear existing power-ups - allow stacking
    if powerup == 'S':
        spread_fire = True
        if 'S' not in active_powerups:
            active_powerups.append('S')
    elif powerup == 'M':
        machine_gun = True
        if 'M' not in active_powerups:
            active_powerups.append('M')
    elif powerup == 'L':
        laser_mode = True
        if 'L' not in active_powerups:
            active_powerups.append('L')
    elif powerup == 'F':
        big_bullets = True
        if 'F' not in active_powerups:
            active_powerups.append('F')
    elif powerup == 'R':
        rapid_fire = True
        if 'R' not in active_powerups:
            active_powerups.append('R')
    elif powerup == 'B':
        # Bomb: clear all targets without affecting existing power-ups
        global score, targets
        score += len(targets)
        targets.clear()


# Initialize additional balls list
balls = []

setup(420, 420, 370, 0)
hideturtle()
up()
tracer(False)
onscreenclick(tap)
onkeypress(handle_key_press, 'r')
listen()
move()
done()
