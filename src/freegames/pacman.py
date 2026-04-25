"""Pacman, classic arcade game.

Exercises

1. Change the board.
2. Change the number of ghosts.
3. Change where pacman starts.
4. Make the ghosts faster/slower.
5. Make the ghosts smarter.
"""

from random import choice, randrange
from turtle import *
import time

from freegames import floor, vector

state = {'score': 0}
path = Turtle(visible=False)
writer = Turtle(visible=False)
aim = vector(10, 0)
pacman = vector(-40, -80)
ghosts = [
    [vector(-180, 160), vector(10, 0), True, 0],
    [vector(-180, -160), vector(0, 10), True, 0],
    [vector(100, 160), vector(0, -10), True, 0],
    [vector(100, -160), vector(-10, 0), True, 0],
]
# fmt: off
tiles = [
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
    0, 1, 1, 1, 1, 1, 1, 1, 0, 1, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0,
    0, 1, 0, 0, 1, 0, 0, 1, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 0, 0,
    0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0,
    0, 1, 0, 0, 1, 0, 1, 0, 0, 0, 1, 0, 1, 0, 0, 1, 0, 0, 0, 0,
    0, 1, 1, 1, 1, 0, 1, 1, 0, 1, 1, 0, 1, 1, 1, 1, 0, 0, 0, 0,
    0, 1, 0, 0, 1, 0, 0, 1, 0, 1, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0,
    0, 1, 0, 0, 1, 0, 1, 1, 1, 1, 1, 0, 1, 0, 0, 0, 0, 0, 0, 0,
    0, 1, 1, 1, 1, 1, 1, 0, 0, 0, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0,
    1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1,
    0, 0, 0, 0, 1, 0, 1, 0, 0, 0, 1, 0, 1, 0, 0, 1, 0, 0, 0, 0,
    0, 1, 1, 1, 1, 1, 1, 1, 0, 1, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0,
    0, 1, 0, 0, 1, 0, 0, 1, 0, 1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0,
    0, 1, 1, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 1, 1, 0, 0, 0, 0,
    0, 0, 1, 0, 1, 0, 1, 0, 0, 0, 1, 0, 1, 0, 1, 0, 0, 0, 0, 0,
    0, 1, 1, 1, 1, 0, 1, 1, 0, 1, 1, 0, 1, 1, 1, 1, 0, 0, 0, 0,
    0, 1, 0, 0, 0, 0, 0, 1, 0, 1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0,
    0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0,
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
]
# fmt: on

power_pellets = []
is_powered = False
power_end_time = 0
last_pellet_spawn = 0


def square(x, y):
    """Draw square using path at (x, y)."""
    path.up()
    path.goto(x, y)
    path.down()
    path.begin_fill()

    for count in range(4):
        path.forward(20)
        path.left(90)

    path.end_fill()


def offset(point):
    """Return offset of point in tiles."""
    x = (floor(point.x, 20) + 200) / 20
    y = (180 - floor(point.y, 20)) / 20
    index = int(x + y * 20)
    return index


def valid(point):
    """Return True if point is valid in tiles."""
    index = offset(point)

    if tiles[index] == 0:
        return False

    index = offset(point + 19)

    if tiles[index] == 0:
        return False

    return point.x % 20 == 0 or point.y % 20 == 0


def get_valid_tiles():
    """Return list of valid tile positions for power pellets."""
    valid_positions = []
    for index in range(len(tiles)):
        if tiles[index] == 1:
            x = (index % 20) * 20 - 200
            y = 180 - (index // 20) * 20
            valid_positions.append((x, y))
    return valid_positions


def spawn_power_pellet():
    """Spawn a power pellet at random valid position."""
    valid_positions = get_valid_tiles()
    if not valid_positions:
        return
    
    for _ in range(10):
        pos = choice(valid_positions)
        pellet_pos = vector(pos[0], pos[1])
        too_close = False
        
        for existing in power_pellets:
            if abs(pellet_pos - existing) < 40:
                too_close = True
                break
        
        if abs(pellet_pos - pacman) < 40:
            too_close = True
        
        if not too_close:
            power_pellets.append(pellet_pos)
            break


def init_power_pellets():
    """Initialize 4 power pellets at random positions."""
    for _ in range(4):
        spawn_power_pellet()


def world():
    """Draw world using path."""
    bgcolor('black')
    path.color('blue')

    for index in range(len(tiles)):
        tile = tiles[index]

        if tile > 0:
            x = (index % 20) * 20 - 200
            y = 180 - (index // 20) * 20
            square(x, y)

            if tile == 1:
                path.up()
                path.goto(x + 10, y + 10)
                path.dot(2, 'white')


def is_middle_row(point):
    """Check if point is in the middle row (row 9, y=0)."""
    y = floor(point.y, 20)
    return y == 0


def wrap_around(point):
    """Wrap point around screen edges if in middle row."""
    if not is_middle_row(point):
        return point
    
    new_point = vector(point.x, point.y)
    
    if new_point.x < -200:
        offset = -200 - new_point.x
        new_point.x = 200 - offset
    elif new_point.x > 180:
        offset = new_point.x - 180
        new_point.x = -200 + offset
    
    return new_point


def get_opposite(course):
    """Return the opposite direction of given course."""
    return vector(-course.x, -course.y)


def get_best_move_away(point, course):
    """Get best move away from pacman, avoiding oscillation."""
    options = [
        vector(10, 0),
        vector(-10, 0),
        vector(0, 10),
        vector(0, -10),
    ]
    
    opposite = get_opposite(course)
    
    valid_options = []
    for opt in options:
        if valid(point + opt):
            valid_options.append(opt)
    
    if not valid_options:
        return course
    
    if len(valid_options) == 1:
        return valid_options[0]
    
    non_opposite_options = [opt for opt in valid_options if not (opt.x == opposite.x and opt.y == opposite.y)]
    
    if non_opposite_options:
        candidates = non_opposite_options
    else:
        candidates = valid_options
    
    max_distance = -float('inf')
    best_moves = []
    
    for opt in candidates:
        new_pos = point + opt
        distance = abs(new_pos - pacman)
        if distance > max_distance:
            max_distance = distance
            best_moves = [opt]
        elif distance == max_distance:
            best_moves.append(opt)
    
    if len(best_moves) == 1:
        return best_moves[0]
    
    same_direction = [opt for opt in best_moves if opt.x == course.x and opt.y == course.y]
    if same_direction:
        return same_direction[0]
    
    return choice(best_moves)


def move():
    """Move pacman and all ghosts."""
    global is_powered, power_end_time, last_pellet_spawn
    
    current_time = time.time()
    
    if is_powered and current_time >= power_end_time:
        is_powered = False
    
    if current_time - last_pellet_spawn >= 10:
        spawn_power_pellet()
        last_pellet_spawn = current_time
    
    for i, ghost in enumerate(ghosts):
        point, course, alive, death_time = ghost
        if not alive and current_time - death_time >= 30:
            valid_positions = get_valid_tiles()
            if valid_positions:
                pos = choice(valid_positions)
                point.x = pos[0]
                point.y = pos[1]
                ghosts[i][2] = True
    
    writer.undo()
    writer.write(state['score'])

    clear()
    
    next_pos = pacman + aim
    if is_middle_row(pacman):
        wrapped_next = wrap_around(next_pos)
        if wrapped_next != next_pos:
            pacman.x = wrapped_next.x
            pacman.y = wrapped_next.y
        elif valid(next_pos):
            pacman.move(aim)
    elif valid(next_pos):
        pacman.move(aim)

    index = offset(pacman)

    if tiles[index] == 1:
        tiles[index] = 2
        state['score'] += 1
        x = (index % 20) * 20 - 200
        y = 180 - (index // 20) * 20
        square(x, y)
    
    pellets_to_remove = []
    for i, pellet in enumerate(power_pellets):
        if abs(pacman - pellet) < 20:
            pellets_to_remove.append(i)
            is_powered = True
            power_end_time = current_time + 30
    
    for i in reversed(pellets_to_remove):
        power_pellets.pop(i)

    up()
    goto(pacman.x + 10, pacman.y + 10)
    if is_powered:
        dot(20, 'purple')
    else:
        dot(20, 'yellow')
    
    for pellet in power_pellets:
        up()
        goto(pellet.x + 10, pellet.y + 10)
        dot(12, 'purple')

    for i, ghost in enumerate(ghosts):
        point, course, alive, death_time = ghost
        if not alive:
            continue
            
        if is_powered:
            best_move = get_best_move_away(point, course)
            if best_move != course:
                course.x = best_move.x
                course.y = best_move.y
        
        if valid(point + course):
            point.move(course)
        else:
            if is_powered:
                best_move = get_best_move_away(point, course)
                course.x = best_move.x
                course.y = best_move.y
            else:
                options = [
                    vector(10, 0),
                    vector(-10, 0),
                    vector(0, 10),
                    vector(0, -10),
                ]
                plan = choice(options)
                course.x = plan.x
                course.y = plan.y

        up()
        goto(point.x + 10, point.y + 10)
        if is_powered:
            dot(20, 'yellow')
        else:
            dot(20, 'red')

    update()

    for i, ghost in enumerate(ghosts):
        point, course, alive, death_time = ghost
        if not alive:
            continue
            
        if abs(pacman - point) < 20:
            if is_powered:
                ghosts[i][2] = False
                ghosts[i][3] = time.time()
                state['score'] += 100
            else:
                return

    ontimer(move, 100)


def change(x, y):
    """Change pacman aim if valid."""
    test_pos = pacman + vector(x, y)
    if is_middle_row(pacman):
        wrapped = wrap_around(test_pos)
        if wrapped != test_pos or valid(test_pos):
            aim.x = x
            aim.y = y
    elif valid(test_pos):
        aim.x = x
        aim.y = y


setup(420, 420, 370, 0)
hideturtle()
tracer(False)
writer.goto(160, 160)
writer.color('white')
writer.write(state['score'])
listen()
onkey(lambda: change(10, 0), 'Right')
onkey(lambda: change(-10, 0), 'Left')
onkey(lambda: change(0, 10), 'Up')
onkey(lambda: change(0, -10), 'Down')
world()
init_power_pellets()
last_pellet_spawn = time.time()
move()
done()
