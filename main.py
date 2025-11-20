import pygame
from game import Game

pygame.init()
from config import SCREEN_W, SCREEN_H

screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
pygame.display.set_caption("Turn-Based 3v3")

clock = pygame.time.Clock()
game = Game(screen)

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        game.handle_event(event)

    game.update()
    screen.fill((30, 30, 40))
    game.draw()
    pygame.display.flip()
    clock.tick(60)

pygame.quit()
