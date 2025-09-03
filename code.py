import RPi.GPIO as GPIO
import time
import random
import pygame
from pygame.locals import *

# GPIO Mode (BCM)
GPIO.setmode(GPIO.BCM)

# Set GPIO Pins
TRIG = 17
ECHO = 27

# Set GPIO direction (IN / OUT)
GPIO.setup(TRIG, GPIO.OUT)
GPIO.setup(ECHO, GPIO.IN)

# Function to get distance from the ultrasonic sensor
def get_distance():
    # Set TRIG to HIGH
    GPIO.output(TRIG, True)

    # Set TRIG after 0.01ms to LOW
    time.sleep(0.00001)
    GPIO.output(TRIG, False)

    StartTime = time.time()
    StopTime = time.time()

    # Save StartTime
    while GPIO.input(ECHO) == 0:
        StartTime = time.time()

    # Save time of arrival
    while GPIO.input(ECHO) == 1:
        StopTime = time.time()

    # Time difference between start and arrival
    TimeElapsed = StopTime - StartTime
    # Multiply with the speed of sound (34300 cm/s)
    # and divide by 2, because the sound wave traveled there and back
    distance = (TimeElapsed * 34300) / 2

    return distance

# Initialize Pygame
pygame.init()

# Screen dimensions
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)

# Set up the display
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Ultrasonic Sensor Game")

# Player settings
player_width = 50
player_height = 50
player_color = GREEN

# Obstacle settings
obstacle_width = 50
obstacle_height = 50
obstacle_color = RED
obstacle_speed = 5

# Clock
clock = pygame.time.Clock()

def main():
    running = True
    player_y = SCREEN_HEIGHT // 2
    player_x = 50

    obstacles = []

    while running:
        for event in pygame.event.get():
            if event.type == QUIT:
                running = False

        # Measure distance
        distance = get_distance()

        # Map distance to screen height
        if distance < 10:
            distance = 10
        elif distance > 80:
            distance = 80
        player_y = SCREEN_HEIGHT - ((distance - 10) / 70) * SCREEN_HEIGHT

        # Move obstacles
        for obstacle in obstacles:
            obstacle['x'] -= obstacle_speed
            if obstacle['x'] < 0:
                obstacles.remove(obstacle)

        # Add new obstacle
        if random.randint(1, 100) > 98:
            new_obstacle = {'x': SCREEN_WIDTH, 'y': random.randint(0, SCREEN_HEIGHT - obstacle_height)}
            obstacles.append(new_obstacle)

        # Check for collisions
        player_rect = pygame.Rect(player_x, player_y, player_width, player_height)
        for obstacle in obstacles:
            obstacle_rect = pygame.Rect(obstacle['x'], obstacle['y'], obstacle_width, obstacle_height)
            if player_rect.colliderect(obstacle_rect):
                print("Game Over")
                running = False

        # Draw everything
        screen.fill(BLACK)
        pygame.draw.rect(screen, player_color, player_rect)
        for obstacle in obstacles:
            pygame.draw.rect(screen, obstacle_color, (obstacle['x'], obstacle['y'], obstacle_width, obstacle_height))

        pygame.display.flip()
        clock.tick(30)

    pygame.quit()
    GPIO.cleanup()

if _name_ == "_main_":
    try:
        main()
    except KeyboardInterrupt:
        print("\nGame interrupted. Exiting...")
    finally:
        GPIO.cleanup()
