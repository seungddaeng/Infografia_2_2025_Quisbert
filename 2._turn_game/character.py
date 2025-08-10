import random
from abilities import Effect, CLASS_ABILITIES

class Character:
    def __init__(self, class_id, name, hp, base_damage, parry_prob, crit_prob):
        self.class_id = class_id
        self.name = name
        self.max_hp = hp
        self.hp = hp
        self.base_damage = base_damage
        self.base_parry = parry_prob
        self.base_crit = crit_prob
        self.active_effects = []
        self.pending_effect = None
        self.alive = True

    def abilities(self):
        return CLASS_ABILITIES[self.class_id]

    def total_parry(self):
        bonus = sum(e.params.get("parry_bonus", 0) for e in self.active_effects)
        return min(0.95, max(0.0, self.base_parry + bonus))

    def total_crit(self):
        overrides = [e.params.get("crit_override", None) for e in self.active_effects if "crit_override" in e.params]
        if overrides:
            return min(0.95, max(0.0, overrides[-1]))
        bonus = sum(e.params.get("crit_bonus", 0) for e in self.active_effects)
        return min(0.95, max(0.0, self.base_crit + bonus))

    def flat_damage_bonus(self):
        return sum(e.params.get("flat_damage_bonus_on_attack", 0) for e in self.active_effects)

    def has_flag(self, flag):
        return any(e.params.get(flag, False) for e in self.active_effects)

    def start_turn(self):
        if self.pending_effect:
            self.active_effects.append(self.pending_effect)
            print(f"{self.label()} activa {self.pending_effect.name}")
            self.pending_effect = None
        heals = 0
        for e in self.active_effects:
            heals += e.params.get("regen_per_turn", 0)
        for e in self.active_effects:
            heals += e.params.get("heal_on_turn_start", 0)
            e.params["heal_on_turn_start"] = 0
        if heals > 0:
            self.heal(heals)
            print(f"{self.label()} se cura {heals} HP ({self.hp}/{self.max_hp})")

    def end_round(self):
        for e in self.active_effects:
            e.tick_round()
        self.active_effects = [e for e in self.active_effects if not e.is_expired()]

    def label(self):
        return f"{self.name} ({self.class_id})"

    def attack(self, target):
        if not self.alive:
            return
        if not target.alive:
            print(f"{target.label()} ya no puede ser atacado")
            return
        dmg = self.base_damage + self.flat_damage_bonus()
        crit = random.random() <= self.total_crit()
        if crit:
            dmg *= 2
        ignore_parry = self.has_flag("ignore_parry_next")
        double_hit = self.has_flag("double_attack_next")
        hits = 2 if double_hit else 1
        total_dealt = 0
        for i in range(hits):
            dealt = target.receive_damage(dmg, ignore_parry)
            total_dealt += dealt
        for e in self.active_effects:
            e.on_attack_consume(self)
        print(f"{self.label()} ataca a {target.label()} por {int(total_dealt)} daño total")

    def receive_damage(self, dmg, ignore_parry=False):
        if self.alive is False:
            return 0
        parried = False
        if not ignore_parry:
            parried = random.random() <= self.total_parry()
        taken = 0 if parried else int(dmg)
        self.hp -= taken
        if self.hp <= 0:
            self.hp = 0
            self.alive = False
            print(f"{self.label()} cae fuera de combate")
        else:
            msg = "parry" if parried else f"-{taken} HP"
            print(f"{self.label()} {msg} ({self.hp}/{self.max_hp})")
        return taken

    def heal(self, amount):
        if not self.alive:
            return
        self.hp = min(self.max_hp, self.hp + int(amount))

    def choose_ability(self, idx):
        abilities = self.abilities()
        if idx < 1 or idx > len(abilities):
            return None
        return abilities[idx - 1]

def build_character(class_id, name):
    class_id = class_id.lower()
    if class_id == "rogue":
        return Character("rogue", name, 100, 18, 0.10, 0.00)
    if class_id == "tank":
        return Character("tank", name, 100, 12, 0.30, 0.20)
    if class_id == "wizard":
        return Character("wizard", name, 100, 8, 0.10, 0.50)
    if class_id == "paladin":
        return Character("paladin", name, 100, 10, 0.35, 0.10)
    return None
