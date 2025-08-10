import random

class Effect:
    def __init__(self, name, duration=0, uses=0, params=None, consume_on_attack_flags=None):
        self.name = name
        self.duration = duration
        self.uses = uses
        self.params = params or {}
        self.consume_on_attack_flags = consume_on_attack_flags or []

    def is_expired(self):
        return self.duration <= 0 and self.uses <= 0 and not self.params

    def tick_round(self):
        if self.duration > 0:
            self.duration -= 1

    def on_attack_consume(self, character):
        consumed = False
        for flag in self.consume_on_attack_flags:
            if self.params.get(flag, False):
                self.params[flag] = False
                consumed = True
        if consumed and self.uses > 0:
            self.uses -= 1

class Ability:
    def __init__(self, name, build_effect_fn, max_charges=None, kind="duration"):
        self.name = name
        self.build_effect_fn = build_effect_fn
        self.max_charges = max_charges
        self.kind = kind

    def build_effect(self, user):
        return self.build_effect_fn(user)

def rogue_abilities():
    def sombras(user):
        return Effect("Sombras", duration=2, params={"parry_bonus": 0.4})
    def golpe_doble(user):
        return Effect("Golpe Doble", duration=0, uses=1, params={"double_attack_next": True}, consume_on_attack_flags=["double_attack_next"])
    return [
        Ability("Sombras (+evasión 2 rondas)", sombras, kind="duration"),
        Ability("Golpe Doble (tu próximo ataque pega 2 veces)", golpe_doble, kind="uses")
    ]

def tank_abilities():
    def fortificar(user):
        return Effect("Fortificar", duration=3, params={"parry_bonus": 0.3})
    def martillazo(user):
        return Effect("Martillazo Potente", duration=0, uses=3, params={"flat_damage_bonus_on_attack": 8})
    return [
        Ability("Fortificar (+defensa 3 rondas)", fortificar, kind="duration"),
        Ability("Martillazo Potente (+8 daño por 3 ataques)", martillazo, kind="uses")
    ]

def wizard_abilities():
    def curacion(user):
        return Effect("Curación", duration=1, params={"heal_on_turn_start": 20})
    def poder_arcano(user):
        return Effect("Poder Arcano", duration=2, params={"crit_override": 0.7, "flat_damage_bonus_on_attack": 5})
    return [
        Ability("Curación (+20 HP al inicio de tu próximo turno)", curacion, kind="duration"),
        Ability("Poder Arcano (alto crítico y +daño 2 rondas)", poder_arcano, kind="duration")
    ]

def paladin_abilities():
    def bendicion(user):
        return Effect("Bendición", duration=2, params={"regen_per_turn": 10, "parry_bonus": 0.2})
    def luz_sagrada(user):
        return Effect("Luz Sagrada", duration=0, uses=2, params={"ignore_parry_next": True, "flat_damage_bonus_on_attack": 12}, consume_on_attack_flags=["ignore_parry_next"])
    return [
        Ability("Bendición (+10 HP/turno y +defensa 2 rondas)", bendicion, kind="duration"),
        Ability("Luz Sagrada (+12 daño e ignora parry por 2 usos)", luz_sagrada, kind="uses")
    ]

CLASS_ABILITIES = {
    "rogue": rogue_abilities(),
    "tank": tank_abilities(),
    "wizard": wizard_abilities(),
    "paladin": paladin_abilities(),
}

def roll_bool(p):
    return random.random() <= p
