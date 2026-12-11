from pokemon_battle_simulator_2.datos.tablaTipos import tablaTipos

class Movimiento:
    def __init__(self, nombre, tipo):
        self.nombre = nombre
        self.tipo = tipo
        self.tablaTipos = tablaTipos

    def ejecutarMov(self):
        pass

class Ataque(Movimiento):
    def __init__(self, nombre, tipo, daño, efecto):
        super().__init__(nombre, tipo)
        self.daño = daño
        self.efecto = efecto

    #Calcula el daño y los efectos a otro pokemon al golpear a otro
    def ejecutarMov(self,pokemon, enemigo):
        dañoHecho = 0

        efectividad = self.tablaTipos[pokemon.tipo][enemigo.tipo]

        #Toma en cuenta la fuerza de pokemon multiplicada por el daño base del ataquee mulplicada por la efectividad efectividad, y a su vez, toma en cuenta la resistencia del pokemon enemido
        dañoHecho = (pokemon.fuerza*self.daño)*efectividad
        dañoHecho -= dañoHecho*enemigo._resistencia

        enemigo.vida -= dañoHecho

        print(f"{pokemon.nombre} utilizo {self.nombre} quitandole {round(dañoHecho)} puntos de vida a {enemigo.nombre}")

class Regeneracion(Movimiento):
    def __init__(self, nombre, tipo, regeneracion, efecto):
        super().__init__(nombre, tipo)
        self.regeneracion = regeneracion
        self.efecto = efecto

    def ejecutarMov(self,pokemon, enemigo):
        regeneracionHecha = pokemon.maxVida*self.regeneracion
        if pokemon.vida + regeneracionHecha >= pokemon.maxVida:
            pokemon.vida = pokemon.maxVida
            print(f"{pokemon.nombre} utilizo {self.nombre} y ha recuperado toda su vida")
        else:
            pokemon.vida += regeneracionHecha
            
            print(f"{pokemon.nombre} utilizo {self.nombre}, recuperando {round(regeneracionHecha)} puntos de vida")


