import random
from character import build_character

def read_int(prompt, min_v=None, max_v=None):
    while True:
        try:
            n = int(input(prompt).strip())
            if min_v is not None and n < min_v:
                continue
            if max_v is not None and n > max_v:
                continue
            return n
        except:
            pass

def read_choice(prompt, choices):
    while True:
        s = input(prompt).strip().lower()
        if s in choices:
            return s

def all_alive(players):
    return [p for p in players if p.alive]

def print_status(players):
    print("== ESTADO ==")
    for p in players:
        vivo = "vivo" if p.alive else "ko"
        print(f"- {p.label()} -> {p.hp} HP [{vivo}]")
    print("============")

def pick_target(players, attacker):
    vivos = [p for p in players if p.alive and p is not attacker]
    if not vivos:
        return None
    while True:
        names = ", ".join([p.name for p in vivos])
        s = input(f"Elige objetivo ({names}): ").strip()
        for p in vivos:
            if p.name.lower() == s.lower():
                return p
        print("Objetivo inválido")

def pick_action(attacker):
    while True:
        s = input(f"{attacker.label()} elige una acción [1 atacar / 2 habilidad]: ").strip()
        if s in ("1","2"):
            return s

def pick_ability(attacker):
    ab = attacker.abilities()
    print("Habilidades:")
    for i,a in enumerate(ab, start=1):
        print(f"{i}) {a.name}")
    idx = read_int("Elige habilidad: ", 1, len(ab))
    return ab[idx-1]

def check_winner(players):
    vivos = [p for p in players if p.alive]
    if len(vivos) == 0:
        return "empate"
    if len(vivos) == 1:
        return vivos[0]
    return None

def main():
    print("Turn Game - 2 a 4 jugadores")
    n = read_int("¿Cuántos jugadores? ", 2, 4)
    opciones = ["rogue","tank","wizard","paladin"]
    jugadores = []
    usados = set()
    for i in range(n):
        print(f"Jugador {i+1}: tipos -> rogue, tank, wizard, paladin")
        tipo = read_choice("Tipo: ", opciones)
        while True:
            nombre = input("Nombre: ").strip()
            if not nombre:
                nombre = tipo
            key = nombre.lower()
            if key in usados:
                print("Ese nombre ya está en uso. Elige otro.")
                continue
            usados.add(key)
            break
        pj = build_character(tipo, nombre)
        jugadores.append(pj)
    ronda = 1
    while True:
        vivos = all_alive(jugadores)
        if len(vivos) <= 1:
            w = check_winner(jugadores)
            if w == "empate":
                print("No queda nadie en pie. ¡Empate!")
            else:
                print(f"¡{w.label()} gana la partida!")
            break
        print_status(jugadores)
        actor = random.choice(vivos)
        print(f"== RONDA {ronda} | Actúa: {actor.label()} ==")
        actor.start_turn()
        if not actor.alive:
            for p in jugadores:
                p.end_round()
            ronda += 1
            continue
        act = pick_action(actor)
        if act == "1":
            objetivo = pick_target(jugadores, actor)
            if objetivo is None:
                print("No hay objetivos disponibles")
            else:
                actor.attack(objetivo)
        else:
            habilidad = pick_ability(actor)
            if actor.pending_effect:
                print("Ya tienes una habilidad pendiente. Pierdes la ronda.")
            else:
                ef = habilidad.build_effect(actor)
                actor.pending_effect = ef
                print(f"{actor.label()} prepara {ef.name}. Entrará en efecto en su próximo turno.")
        for p in jugadores:
            p.end_round()
        ronda += 1

if __name__ == "__main__":
    main()
