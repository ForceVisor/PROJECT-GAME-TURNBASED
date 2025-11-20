import pygame
import os
from characters import Character
from config import *

ASSETS = "assets"

class Game:
    def __init__(self, screen):
        self.screen = screen
        self.font = pygame.font.SysFont("arial", 28)
        self.small_font = pygame.font.SysFont("arial", 20)
        self.big_font = pygame.font.SysFont("arial", 36)

        base_x_left = 60
        y_positions = [80, 240, 400]
        base_x_right = SCREEN_W - 60 - 64

        self.p1_chars = [
            Character("Blaze", "Attacker", 80, 25, 5, os.path.join(ASSETS,"attacker.png"), (base_x_left, y_positions[0])),
            Character("Guardor", "Shielder", 120, 10, 20, os.path.join(ASSETS,"shielder.png"), (base_x_left, y_positions[1])),
            Character("Florin", "Healer", 70, 10, 5, os.path.join(ASSETS,"healer.png"), (base_x_left, y_positions[2])),
        ]

        self.p2_chars = [
            Character("Blaze", "Attacker", 80, 25, 5, os.path.join(ASSETS,"attacker.png"), (base_x_right, y_positions[0])),
            Character("Guardor", "Shielder", 120, 10, 20, os.path.join(ASSETS,"shielder.png"), (base_x_right, y_positions[1])),
            Character("Florin", "Healer", 70, 10, 5, os.path.join(ASSETS,"healer.png"), (base_x_right, y_positions[2])),
        ]

        # Shield tuning: apply to each ally via Character.apply_temp_def
        self.SHIELD_VALUE = 10
        self.SHIELD_DURATION = 1

        self.turn = 1
        self.turn_counter = 1
        self.state = "select_character"
        self.selected_character = None
        self.action = None

        # UI rectangles
        self.panel_rect = pygame.Rect((SCREEN_W//2 - 140, SCREEN_H - 220), (280, 180))
        self.attack_btn = pygame.Rect(self.panel_rect.x + 30, self.panel_rect.y + 30, 220, 46)
        self.heal_btn = pygame.Rect(self.panel_rect.x + 30, self.panel_rect.y + 86, 220, 46)
        self.shield_btn = pygame.Rect(self.panel_rect.x + 30, self.panel_rect.y + 142, 220, 28)

        self.hover_attack = False
        self.hover_heal = False
        self.hover_shield = False

    def current_player_chars(self):
        return self.p1_chars if self.turn == 1 else self.p2_chars

    def enemy_chars(self):
        return self.p2_chars if self.turn == 1 else self.p1_chars

    def alive_characters(self, chars):
        return [c for c in chars if c.alive]

    def total_team_hp(self, chars):
        return sum(c.hp for c in chars)

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            mx, my = event.pos
            self.hover_attack = self.attack_btn.collidepoint(mx, my)
            self.hover_heal = self.heal_btn.collidepoint(mx, my)
            self.hover_shield = self.shield_btn.collidepoint(mx, my)

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos

            if self.state == "select_character":
                chosen = self.find_clicked_character(mx, my, self.current_player_chars())
                if chosen:
                    self.clear_selection()
                    self.selected_character = chosen
                    chosen.selected = True
                    self.state = "select_action"

            elif self.state == "select_action":
                if self.attack_btn.collidepoint(mx, my):
                    self.action = "attack"
                    self.state = "select_target"
                    self.mark_targets()
                    return

                if self.heal_btn.collidepoint(mx, my) and self.selected_character and self.selected_character.role == "Healer":
                    self.action = "heal"
                    self.state = "select_target"
                    self.mark_targets(friends=True)
                    return

                if self.shield_btn.collidepoint(mx, my) and self.selected_character and self.selected_character.role == "Shielder":
                    self.execute_shield(self.selected_character)
                    self.clear_selection()
                    self.end_turn()
                    return

                if not self.panel_rect.collidepoint(mx, my):
                    self.clear_selection()

            elif self.state == "select_target":
                if self.action == "attack":
                    target = self.find_clicked_character(mx, my, self.enemy_chars())
                    if target:
                        # now Character.take_damage will include target.temp_def automatically
                        self.execute_attack(self.selected_character, target)
                        self.clear_selection()
                        self.end_turn()
                        return

                if self.action == "heal":
                    friend = self.find_clicked_character(mx, my, self.current_player_chars())
                    if friend:
                        self.execute_heal(self.selected_character, friend)
                        self.clear_selection()
                        self.end_turn()
                        return

    def find_clicked_character(self, mx, my, char_list):
        for c in char_list:
            if not c.alive:
                continue
            if c.rect.collidepoint(mx, my):
                return c
        return None

    def clear_selection(self):
        if self.selected_character:
            self.selected_character.selected = False
        for c in self.p1_chars + self.p2_chars:
            c.targeted = False
        self.selected_character = None
        self.action = None
        self.state = "select_character"

    def mark_targets(self, friends=False):
        if friends:
            for c in self.current_player_chars():
                c.targeted = c.alive
        else:
            for c in self.enemy_chars():
                c.targeted = c.alive

    def execute_attack(self, actor, target):
        # target.take_damage uses effective_defense() internally (base + temp)
        if actor is None or target is None:
            return
        dmg = target.take_damage(actor)
        print(f"{actor.name} attacked {target.name} for {dmg} dmg (target eff_def={target.effective_defense()})")

    def execute_heal(self, actor, friend):
        if actor is None or friend is None:
            return
        healed = friend.heal(15)
        print(f"{actor.name} healed {friend.name} for {healed}")

    def execute_shield(self, actor):
        # apply temp_def to all alive allies of actor's team
        if actor in self.p1_chars:
            allies = [c for c in self.p1_chars if c.alive]
        else:
            allies = [c for c in self.p2_chars if c.alive]

        for ally in allies:
            ally.apply_temp_def(self.SHIELD_VALUE, self.SHIELD_DURATION)

        print(f"{actor.name} used SHIELD: +{self.SHIELD_VALUE} DEF to {len(allies)} allies for {self.SHIELD_DURATION} turn(s)")

    def end_turn(self):
        # swap turn
        self.turn_counter += 1
        self.turn = 2 if self.turn == 1 else 1

        # tick per-character temp buffs (decrement durations and remove expired temp_def)
        for c in self.p1_chars + self.p2_chars:
            c.tick_temp_buffs()

        # reset selection flags
        for c in self.p1_chars + self.p2_chars:
            c.selected = False
            c.targeted = False
        self.selected_character = None
        self.action = None
        self.state = "select_character"

    def update(self):
        if not any(c.alive for c in self.p1_chars):
            print("Player 2 wins!")
        if not any(c.alive for c in self.p2_chars):
            print("Player 1 wins!")

    def draw(self):
        for c in self.p1_chars + self.p2_chars:
            c.draw(self.screen)

        # show team HP totals
        p1_total = self.total_team_hp(self.p1_chars)
        p2_total = self.total_team_hp(self.p2_chars)
        p1_txt = self.small_font.render(f"P1 HP: {p1_total}", True, WHITE)
        p2_txt = self.small_font.render(f"P2 HP: {p2_total}", True, WHITE)
        self.screen.blit(p1_txt, (20, 10))
        self.screen.blit(p2_txt, (SCREEN_W - 20 - p2_txt.get_width(), 10))

        # turn text
        txt = self.big_font.render(f"Player {self.turn}'s Turn", True, WHITE)
        self.screen.blit(txt, (SCREEN_W//2 - txt.get_width()//2, 8))

        # UI panel and buttons (same style as before)
        pygame.draw.rect(self.screen, (40,40,45), self.panel_rect, border_radius=10)
        pygame.draw.rect(self.screen, (80,80,80), self.panel_rect, 2, border_radius=10)
        title = self.small_font.render("Actions", True, WHITE)
        self.screen.blit(title, (self.panel_rect.x + 14, self.panel_rect.y + 8))

        attack_color = (90,30,30) if not self.hover_attack else (130,50,50)
        pygame.draw.rect(self.screen, attack_color, self.attack_btn, border_radius=8)
        pygame.draw.rect(self.screen, (20,20,20), self.attack_btn, 2, border_radius=8)
        a_txt = self.font.render("ATTACK", True, WHITE)
        self.screen.blit(a_txt, (self.attack_btn.centerx - a_txt.get_width()//2, self.attack_btn.centery - a_txt.get_height()//2))

        heal_enabled = (self.selected_character is not None and self.selected_character.role == "Healer")
        heal_color = (40,120,40) if heal_enabled and self.hover_heal else ((80,80,80) if heal_enabled else (40,40,40))
        pygame.draw.rect(self.screen, heal_color, self.heal_btn, border_radius=8)
        pygame.draw.rect(self.screen, (20,20,20), self.heal_btn, 2, border_radius=8)
        h_txt = self.font.render("HEAL", True, WHITE if heal_enabled else (130,130,130))
        self.screen.blit(h_txt, (self.heal_btn.centerx - h_txt.get_width()//2, self.heal_btn.centery - h_txt.get_height()//2))

        shield_enabled = (self.selected_character is not None and self.selected_character.role == "Shielder")
        shield_color = (50,60,140) if shield_enabled and self.hover_shield else ((90,90,120) if shield_enabled else (40,40,40))
        pygame.draw.rect(self.screen, shield_color, self.shield_btn, border_radius=8)
        pygame.draw.rect(self.screen, (20,20,20), self.shield_btn, 2, border_radius=8)
        s_txt = self.small_font.render("SHIELD (team)", True, WHITE if shield_enabled else (150,150,150))
        self.screen.blit(s_txt, (self.shield_btn.centerx - s_txt.get_width()//2, self.shield_btn.centery - s_txt.get_height()//2))

        inst = self.small_font.render("Click your character → action → target", True, (200,200,200))
        self.screen.blit(inst, (SCREEN_W//2 - inst.get_width()//2, SCREEN_H - 10 - inst.get_height()))
