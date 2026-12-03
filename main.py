import pygame
import sys
import others
import account
pygame.init()
SCREEN_WIDTH = 1400
SCREEN_HEIGHT = 750
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("CET COOPERATIVE STORE")
bg_image = pygame.image.load("background.png").convert()
bg_image = pygame.transform.scale(bg_image, (SCREEN_WIDTH, SCREEN_HEIGHT))
RED = (255, 0, 0)
shop = pygame.Rect(300,285,180,47)
login = pygame.Rect(1334,30,40,40)
running = True

while running:
    screen.blit(bg_image, (0, 0))
    #pygame.draw.rect(screen, RED, login)
    a,b = pygame.mouse.get_pos()
    print(a,b)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.MOUSEBUTTONDOWN:
            if shop.collidepoint(event.pos):
                others.category()
        if event.type == pygame.MOUSEBUTTONDOWN:
            if login.collidepoint(event.pos):
                account.login()
    pygame.display.flip()


pygame.quit()
sys.exit()