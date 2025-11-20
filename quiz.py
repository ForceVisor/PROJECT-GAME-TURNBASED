import pygame
from config import *

class MathQuiz:
    def __init__(self):
        self.active = False
        self.question = ""
        self.answer = 0
        self.user_input = ""

        self.font = pygame.font.SysFont("arial", 28)

    def generate_question(self):
        import random
        a = random.randint(1,10)
        b = random.randint(1,10)
        self.question = f"{a} + {b} = ?"
        self.answer = a + b
        self.user_input = ""
        self.active = True

    def handle_event(self, event):
        if not self.active: 
            return

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                if self.user_input.isdigit():
                    if int(self.user_input) == self.answer:
                        self.active = False
                        return "correct"
                self.active = False
                return "wrong"

            elif event.key == pygame.K_BACKSPACE:
                self.user_input = self.user_input[:-1]
            else:
                if event.unicode.isdigit():
                    self.user_input += event.unicode

    def draw(self, screen):
        if not self.active:
            return

        pygame.draw.rect(screen, (50,50,120), (300,150,400,300))
        
        q = self.font.render(self.question, True, WHITE)
        ans = self.font.render(self.user_input, True, WHITE)
        
        screen.blit(q, (350,200))
        screen.blit(ans, (350,260))
