import pygame
import sys
pygame.init()
SCREEN_WIDTH = 1400
SCREEN_HEIGHT = 750
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("CET COOPERATIVE STORE")
bg_image = pygame.image.load("category.png").convert()
bg_image = pygame.transform.scale(bg_image, (SCREEN_WIDTH, SCREEN_HEIGHT))

shop = pygame.Rect(270,175,180,47)
def category():
    run=True
    while run:
        screen.blit(bg_image, (0, 0))
        a,b = pygame.mouse.get_pos()
        #print(a,b)
        pygame.draw.rect(screen, (252,253,0),shop)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
            if event.type == pygame.MOUSEBUTTONDOWN:
                if shop.collidepoint(event.pos):
                    print(True)
        

        
        
        pygame.display.flip()

    pygame.quit()
    sys.exit()
