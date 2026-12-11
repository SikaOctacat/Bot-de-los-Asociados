from pokemon_battle_simulator_2.datos.pokedex import pokedex
from pokemon_battle_simulator_2.utilidades import barraXp
from pokemon_battle_simulator_2.modelos.movimientos import *

#Inicia un combate entre 2 pokemones
def combate(pokemones):
    global mov

    pkLlaves = list(pokemones.keys())

    while True:
        for pokemon in pokemones.values():
            print(f"Vida de {pokemon.nombre}: {round(pokemon.vida)}")
        print("")


        for turno in pokemones.values():
            print(f"Turno de {turno.nombre}! \n")
            print("\n".join(turno.movimientos) + "\n")
            
            #Actualiza la barra de XP
            barraXp(turno.xp,turno._progresion[turno.nivel],turno._progresion[turno.nivel + 1], 50)

            movimiento = int(input("Selecciones el movimiento que quiere usar por su numero ")) - 1

            #Esto evalua como indentificar al pokemon enemigo
            if len(pkLlaves) < 3:
                objetivo = pkLlaves[pkLlaves.index(turno.nombre) - 1]

            turno.usar(mov[turno.movimientos[movimiento]], pokemones[objetivo])

            if pokemones[objetivo].vida <= 0:
                turno.procesarXP(pokemones[objetivo])




#Lista de pokemons habidos en el equipo

#Lista de movimientos aprendibles por los pokemons
mov = {
    "Abalanzarce": Ataque(nombre="Abalanzarce",
                          tipo="normal",
                          daño= 1,
                          efecto= False),
    "Estocada": Ataque(nombre="Estocada",
                       tipo="planta",
                       daño=5, 
                       efecto=False),
    "Bola de fuego": Ataque(nombre="Bola de fuego", 
                            tipo="fuego", 
                            daño=5, 
                            efecto=False),

    "Fotosintesis": Regeneracion(nombre="Fotosintesis",
                                 tipo="planta",
                                 regeneracion=0.3,
                                 efecto=False)
}

#Aqui inc
pokedex["Volcanus"].aprenderAtq(mov["Bola de fuego"])
pokedex["Gife"].aprenderAtq(mov["Estocada"])
pokedex["Gife"].aprenderAtq(mov["Fotosintesis"])

combate(pokedex)