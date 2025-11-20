import pygame

class Character:
    SPRITE_W = 64
    SPRITE_H = 64

    def __init__(self, name, role, max_hp, atk, defense, image_path, pos):
        self.name = name
        self.role = role
        self.max_hp = max_hp
        self.hp = max_hp
        self.atk = atk
        self.defense = defense  # base defense

        # temporary defense buff (added on top of base defense)
        self.temp_def = 0
        # remaining turns for the temporary defense buff (per-character)
        self.temp_def_turns = 0

        try:
            img = pygame.image.load(image_path).convert_alpha()
            self.image = pygame.transform.scale(img, (64, 64))
        except Exception:
            self.image = pygame.Surface((64,64), pygame.SRCALPHA)
            self.image.fill((200,0,200,150))
        self.pos = pos

        self.alive = True
        self.selected = False
        self.targeted = False

    @property
    def rect(self):
        x, y = self.pos
        w, h = self.image.get_size()
        return pygame.Rect(x, y, w, h)

    def effective_defense(self):
        """Return defense including temporary buffs."""
        return (self.defense or 0) + (self.temp_def or 0)

    def take_damage(self, attacker, extra_defense=0):
        """
        Calculate damage using attacker's atk and this character's effective defense.
        extra_defense can be used for external modifiers (kept for compatibility).
        """
        if attacker is None:
            return 0
        atk_val = getattr(attacker, "atk", 0)
        eff_def = self.effective_defense() + (extra_defense or 0)
        dmg = atk_val - eff_def
        if dmg < 1:
            dmg = 1
        self.hp -= dmg
        if self.hp <= 0:
            self.hp = 0
            self.alive = False
        return dmg

    def apply_temp_def(self, amount, turns):
        """Add temporary defense buff to this character."""
        # stack buffs (adds to temp_def) and set/extend turns
        self.temp_def += amount
        # set turns to maximum of existing or new (so new shield can refresh)
        self.temp_def_turns = max(self.temp_def_turns, turns)

    def tick_temp_buffs(self):
        """Decrease temp buff duration by 1; remove buff when finished."""
        if self.temp_def_turns > 0:
            self.temp_def_turns -= 1
            if self.temp_def_turns <= 0:
                self.temp_def = 0
                self.temp_def_turns = 0

    def heal(self, amount):
        if not self.alive:
            return 0
        old = self.hp
        self.hp = min(self.max_hp, self.hp + amount)
        return self.hp - old

    def draw(self, screen):
        screen.blit(self.image, self.pos)
        # HP bar
        bar_w = 80
        bar_h = 8
        bx = self.pos[0] + (self.image.get_width() - bar_w)//2
        by = self.pos[1] - 14
        pygame.draw.rect(screen, (60,60,60), (bx, by, bar_w, bar_h))
        ratio = (self.hp / self.max_hp) if self.max_hp > 0 else 0
        pygame.draw.rect(screen, (0,200,0), (bx, by, int(bar_w * ratio), bar_h))

        # draw small temp_def indicator (optional)
        if self.temp_def > 0:
            try:
                font = pygame.font.SysFont("arial", 14)
                txt = font.render(f"+{self.temp_def}", True, (200,200,100))
                screen.blit(txt, (self.pos[0], self.pos[1] - 32))
            except Exception:
                pass

        if self.selected:
            pygame.draw.rect(screen, (255,215,60), (self.pos[0]-6, self.pos[1]-6, self.image.get_width()+12, self.image.get_height()+12), 4)
        if self.targeted:
            pygame.draw.rect(screen, (220,30,30), (self.pos[0]-6, self.pos[1]-6, self.image.get_width()+12, self.image.get_height()+12), 3)
