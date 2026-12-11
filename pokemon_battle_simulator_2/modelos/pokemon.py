from pokemon_battle_simulator_2.utilidades import sucesion

class Pokemon:
    def __init__(self, nombre,tipo,nivel, progresion,fuerza,resistencia,vida):
        self.nombre = nombre
        self.tipo = tipo

        self.nivel = nivel
        self._progresion = sucesion(progresion)
        self._proporcionProgresion = progresion
        self.xp = self._progresion[nivel]
        self.siguienteNivelXp = self._progresion[nivel + 1]
        
        self._resistencia = (resistencia/100)*nivel
        self.resistencia = self._resistencia*100
        self.fuerza = fuerza*(progresion**nivel)

        # La vida que das como parametro no es la vida absoluta, es mas la relativa al nivel
        self.maxVida = vida*(progresion**nivel)
        self.vida = self.maxVida


        self.movimientos = ["Abalanzarce"] 
    

    def procesarXP(self, enemigo):
        # Hely del pasado, POR QUE ESTO NO TIENE NINGUN COMENTARIO? XD
        # Bueno, tendre que hacerlo yo

        #Primera calcula el XP del enemigo avanzado por encima de su nivel actual
        xpExcesoNivel = (enemigo.xp - enemigo._progresion[enemigo.nivel])

        #Calcula la diferencia del nivel anterior del enemigo con el nivel actual (Esto no incluye el excendente anterior)
        diferenciaXpAnterior = enemigo._progresion[enemigo.nivel]-enemigo._progresion[enemigo.nivel-1]

        #Multiplicando ambos, obtenemos progresion exacta respecto al anterior nivel tomando en cuenta el exceso
        proporcionEspecifica = (xpExcesoNivel/(diferenciaXpAnterior))

        #Tomamos en cuenta cuanto representa la proporcion especifica con la progresion real del enemigo, y la tranformamos la del pokemon del atacante
        nuevaProporcionRelativa = (proporcionEspecifica/enemigo._proporcionProgresion)*self._proporcionProgresion

        #Aca, se toma el xp equivalente del nivel de la progresion del pokemon atacante, sumado al xp excedente respectivo a la nuevo proporcion relativa
        xpConversion = self._progresion[enemigo.nivel] + ((self._progresion[enemigo.nivel]-self._progresion[enemigo.nivel-1])*nuevaProporcionRelativa)

        #Indica por cuanto se divide xp ya convertido 
        perdida = 3

        #Esto regula que el valor no se haga muy grande
        proporcionXp = (xpConversion/perdida)/self.xp
        maxproporcionXp = 30

        if proporcionXp > maxproporcionXp:
            proporcionXp = maxproporcionXp


        #Finalmente, toma el xp calculado, le multiplica
        self.xp += round(self.xp*proporcionXp)

        #Avisa si se ha subido de nivel y actualiza la estadisticias adyacentes a eso
        while self.xp >= self.siguienteNivelXp:
            self.nivel += 1
            self.siguienteNivelXp = self._progresion[self.nivel + 1]
            print(f"{self.nombre} ha subido a nivel {self.nivel}!")
            self.actualizarStats()

    #Permite que un pokemon ejecute un movimiento y quizas otras cosas
    def usar(self, movimiento, enemigo):
        if movimiento.nombre not in self.movimientos:
            print(f"{self.nombre} no conoce el movimiento {movimiento.nombre}")
        else:
            movimiento.ejecutarMov(self, enemigo)
        
    #Gestiona el proceeso de aprender un ataque
    def aprenderAtq(self, movimiento):
        if self.tipo != movimiento.tipo:
            print(f"{self.nombre} no puede aprender {movimiento.nombre}")
        else:
            self.movimientos.append(movimiento.nombre)
            print(f"{self.nombre} aprendio {movimiento.nombre} con exito!")

    #Muestra las stats de un pokemon
    def stats(self):
        print(f"Estadisticas de {self.nombre}: \n")

        for stat in self.__dict__.items():
            stat = list(stat)
            if stat[0].startswith("_"):
                continue
            if type(stat[1]) == float:
                stat[1] = round(stat[1])

            
            print(stat)
            
        print("")

    def actualizarStats(self):
        self._resistencia = (self._resistencia/(self.nivel-1))*self.nivel
        self.resistencia = self._resistencia*100
        self.fuerza = self.fuerza*self._proporcionProgresion
        
        vidaPorcetual = self.vida/self.maxVida
        self.maxVida = self.maxVida*self._proporcionProgresion
        self.vida = self.maxVida*vidaPorcetual