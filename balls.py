# Imports
import sys
import pygame as pg
import random as rd
from pygame.locals import *

# Init
pg.init()
pg.display.set_caption("BALLZ")

# Functions
# Clamp
def clamp(n, smallest = 0, largest = None) -> int | float:
	if largest is None: largest = n + 1
	return max(smallest, min(n, largest))

# Random Color
def rand_color() -> pg.Color:
	return pg.Color((rd.randint(0,255), rd.randint(0, 255), rd.randint(0,255)))

# Variables
surface = pg.display.set_mode((600, 1200))
clock = pg.time.Clock()
w = surface.get_width()
h = surface.get_height()
bg_color = pg.Color("black")
counter_font = pg.font.Font(None, min([w, h])-20)
win_font = pg.font.Font(None, int(w/4))
BG_COLOR_EVENT = 24
BALL_MOVE_EVENT = 25
pg.time.set_timer(BG_COLOR_EVENT, 16)
pg.time.set_timer(BALL_MOVE_EVENT, 16)

# Settings
mode = 0 # 0 = One giant ball, tapping splits em into 2 smaller ones. 1 = Many small ballz, tapping only makes em smaller.
speed = 30 # launch speed
min_size = 15 # minimum size to delete ballz

# B A L L
class Ball():
	def __init__(self):
		self.pos = pg.math.Vector2(0, 0)
		self.vel = pg.math.Vector2(0,0)
		self.size = 0
		self.drag = rd.uniform(0.02, 0.05)
		self.color = rand_color()

# Creating the ballz
ballz = []
# One Giant Ball
if mode == 0:
	ball = Ball()
	ball.size = (min(w, h) / 2) - 50
	ball.pos = pg.math.Vector2(surface.get_rect().center)
	ballz.append(ball)
	
# Multiple Small Ballz
elif mode == 1:
	for _ in range(rd.randint(30,50)):
		ball = Ball()
		ball.size = rd.randint(20, 200)
		ball.pos = pg.math.Vector2(rd.randint(0, w), rd.randint(0, h))
		ballz.append(ball)

# Game loop
while True:
	# Events
	for ev in pg.event.get():
		# Exit
		if ev.type == QUIT:
			pg.quit()
			sys.exit()
		elif ev.type == KEYDOWN:
			if ev.key == K_ESCAPE:
				pg.quit()
				sys.exit()

		# RGB background
		elif ev.type == BG_COLOR_EVENT:
			bg_color.hsva = ((pg.time.get_ticks()/32) % 360, 80, 100, 100)
			
		# Ball move
		elif ev.type == BALL_MOVE_EVENT:
			for ball in ballz:
				ball.pos += pg.math.Vector2(ball.vel * rd.uniform(speed*0.5, speed*1.5))
				ball.vel = ball.vel.lerp((0,0), ball.drag)
							
		# Tapping
		elif ev.type == MOUSEBUTTONDOWN:
			if ev.button in [1, 3]: # Left or Right click
				new_ballz = []
				for ball in ballz:
					if (ball.pos - ev.pos).length() < ball.size:
						ball.size *= 0.8

						try:
							ball.vel.update((ball.pos - ev.pos).normalize())
						except ValueError:
							ball.vel.update(rd.uniform(-1,1), rd.uniform(-1,1))
							
						# Splitting
						if mode == 0:
							ball2 = Ball()
							ball2.pos = ball.pos.copy()
							ball2.size = ball.size
							
							ball2.vel = ball.vel.copy() * -1
							ball2.color = pg.Color(ball.color)
							ball2.color.hsva = (clamp(ball2.color.hsva[0] + 15, 0, 360), 65, 90, 100)
							ball.color.hsva = (clamp(ball.color.hsva[0] - 15, 0, 360), 65, 90, 100)
							new_ballz.append(ball2)
				ballz += new_ballz
			
	# Deletes ballz too small
	for ball in ballz:
		if ball.size < min_size:
			ballz.remove(ball)
	
	# Wall collision
	for ball in ballz:
		if ball.pos.x - ball.size < 0 or ball.pos.x + ball.size > w:
			ball.vel.reflect_ip((1, 0))
			ball.pos.x = clamp(ball.pos.x, 0 + ball.size, w - ball.size)
		if ball.pos.y - ball.size < 0 or ball.pos.y + ball.size > h:
			ball.vel.reflect_ip((0, 1))
			ball.pos.y = clamp(ball.pos.y, 0 + ball.size, h - ball.size)
		              
	
	# Rendering
	clock.tick(60)
	surface.fill(bg_color)
	
	# Ball counter
	if len(ballz) > 0:
		count_string = str(len(ballz))
		counter_text = counter_font.render(count_string, True, "gray25")
	# You Win text
	else:
		counter_text = win_font.render("YOU WIN!", True, "gray25")
	counter_text_rect = counter_text.get_rect(center=(w/2, h/2))
	surface.blit(counter_text, counter_text_rect) # laggy on Pydroid
		
	# Drawing the ballz
	for ball in ballz:
		# Outline
		outline_color = ball.color.lerp(pg.Color("black"), 0.15)
		pg.draw.circle(
			surface,
			outline_color,
			ball.pos,
			ball.size
			)
		
		# Ball
		pg.draw.circle(
			surface,
			ball.color,
			ball.pos,
			(ball.size * 0.9)
		)


	# End
	pg.display.update()
	