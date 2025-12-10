"""Cannon, hitting targets with projectiles with power-ups system.

Extended features:
1. Basic and special enemies with letter markers
2. Power-ups system with Contra-style stacking
3. Multiple fire modes: spread, machine gun, laser, etc.
4. Score tracking and game over with reset
"""

from random import randrange, choice
from turtle import *
from time import sleep

from freegames import vector

# Game state
balls = []
speed = vector(0, 0)
targets = []
score = 0
game_over = False

# Power-up state
active_powerups = set()
POWERUP_TYPES = ['S', 'M', 'L', 'F', 'R', 'B']

# Enemy types
class Enemy:
    """Enemy class with type and power-up drop."""
    def __init__(self, x, y, enemy_type='basic', powerup=None):
        self.pos = vector(x, y)
        self.enemy_type = enemy_type
        self.powerup = powerup

def tap(x, y):
    """Respond to screen tap with current fire mode."""
    global balls, speed
    
    if game_over:
        return
        
    if 'M' in active_powerups:
        # Machine gun mode: 3 shots in quick succession
        def shoot_mg():
            """Machine gun burst."""
            for i in range(3):
                ball = vector(-199, -199)
                shoot_speed = vector((x + 200) / 25, (y + 200) / 25)
                
                # Apply speed boost if active
                if 'R' in active_powerups:
                    shoot_speed *= 2
                    
                balls.append((ball, shoot_speed.copy()))
                sleep(0.2)
        
        ontimer(shoot_mg, 0)
    elif 'S' in active_powerups:
        # Spread mode: 5 shots in fan pattern
        base_speed_x = (x + 200) / 25
        base_speed_y = (y + 200) / 25
        
        # Apply speed boost if active
        speed_multiplier = 2 if 'R' in active_powerups else 1
        
        angles = [-0.2, -0.1, 0, 0.1, 0.2]
        for angle in angles:
            ball = vector(-199, -199)
            shoot_speed = vector(base_speed_x + angle, base_speed_y)
            shoot_speed *= speed_multiplier
            balls.append((ball, shoot_speed.copy()))
    else:
        # Default single shot
        ball = vector(-199, -199)
        shoot_speed = vector((x + 200) / 25, (y + 200) / 25)
        
        # Apply speed boost if active
        if 'R' in active_powerups:
            shoot_speed *= 2
            
        balls.append((ball, shoot_speed.copy()))

def inside(xy):
    """Return True if xy within screen."""
    return -200 < xy.x < 200 and -200 < xy.y < 200

def draw_powerups():
    """Draw active powerups in top-right corner."""
    goto(150, 180)
    color('white')
    write("状态: " + (", ".join(sorted(active_powerups)) if active_powerups else "默认"),
          align='right', font=('Courier', 10, 'bold'))

def draw_score():
    """Draw current score in top-left corner."""
    goto(-180, 180)
    color('white')
    write(f"分数: {score}", align='left', font=('Courier', 10, 'bold'))

def draw_game_over():
    """Draw game over screen."""
    goto(0, 0)
    color('red')
    write("游戏结束!", align='center', font=('Courier', 20, 'bold'))
    goto(0, -30)
    write("按R键重新开始", align='center', font=('Courier', 12, 'normal'))

def draw():
    """Draw balls, targets, and UI elements."""
    clear()

    # Draw targets
    for target in targets:
        goto(target.pos.x, target.pos.y)
        if target.enemy_type == 'special':
            dot(20, 'red')
            goto(target.pos.x, target.pos.y - 12)
            color('white')
            write(target.powerup, align='center', font=('Courier', 10, 'bold'))
            color('black')
        else:
            dot(20, 'blue')

    # Draw balls with size power-up
    ball_size = 6
    if 'F' in active_powerups:
        ball_size = 30
        
    for ball, _ in balls:
        if inside(ball):
            goto(ball.x, ball.y)
            dot(ball_size, 'red')

    # Draw UI
    draw_score()
    draw_powerups()
    
    if game_over:
        draw_game_over()

    update()
def apply_powerup(powerup_type):
    """Apply power-up effect."""
    global score, targets
    
    if powerup_type == 'B':
        # Clear screen bonus
        score += len(targets)
        targets.clear()
    else:
        # Replace existing powerups of same category
        # Remove any existing weapon powerups before adding new one
        weapon_powerups = {'S', 'M', 'L'}
        if powerup_type in weapon_powerups:
            active_powerups.difference_update(weapon_powerups)
        
        active_powerups.add(powerup_type)

def move():
    """Move balls and targets."""
    global score, game_over
    
    if game_over:
        return

    # Spawn targets
    if randrange(40) == 0:
        y = randrange(-150, 150)
        if randrange(100) < 80:
            # 80% chance for basic enemy
            target = Enemy(200, y, 'basic')
        else:
            # 20% chance for special enemy with random powerup
            powerup = choice(POWERUP_TYPES)
            target = Enemy(200, y, 'special', powerup)
        targets.append(target)

    # Move targets
    for target in targets:
        target.pos.x -= 0.5

    # Move balls
    balls_to_remove = []
    
    for idx, (ball, ball_speed) in enumerate(balls):
        if inside(ball):
            # Apply gravity unless laser mode is active
            if 'L' not in active_powerups:
                ball_speed.y -= 0.35
            ball.move(ball_speed)
        else:
            balls_to_remove.append(idx)
    
    # Remove balls that went off screen
    for idx in reversed(balls_to_remove):
        del balls[idx]

    # Check for collisions
    targets_to_remove = []
    balls_to_remove = []
    
    for t_idx, target in enumerate(targets):
        for b_idx, (ball, _) in enumerate(balls):
            ball_size = 6 if 'F' not in active_powerups else 30
            collision_radius = 13 + (ball_size / 2)
            
            if abs(target.pos - ball) < collision_radius:
                score += 1
                targets_to_remove.append(t_idx)
                balls_to_remove.append(b_idx)
                
                # Apply powerup if special enemy
                if target.enemy_type == 'special' and target.powerup:
                    apply_powerup(target.powerup)
                break
    
    # Remove hit targets and balls
    for idx in reversed(targets_to_remove):
        del targets[idx]
    
    for idx in reversed(balls_to_remove):
        del balls[idx]

    # Check for game over (target reached left side)
    for target in targets:
        if target.pos.x < -200:
            game_over = True
            break

    draw()
    ontimer(move, 50)

def reset_game():
    """Reset game state to initial conditions."""
    global balls, targets, score, game_over, active_powerups
    
    balls = []
    targets = []
    score = 0
    game_over = False
    active_powerups = set()
    
    # Restart game loop
    move()

def handle_key_press():
    """Handle key presses for game reset."""
    global game_over
    
    if game_over:
        reset_game()

def main():
    """Main game setup."""
    setup(420, 420, 370, 0)
    bgcolor('black')
    hideturtle()
    up()
    tracer(False)
    onscreenclick(tap)
    onkeypress(handle_key_press, 'r')
    listen()
    move()
    done()

if __name__ == '__main__':
    main()
