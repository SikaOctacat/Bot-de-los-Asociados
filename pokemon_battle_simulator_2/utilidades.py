#Esto genera la sucesión para subir de nivel
def sucesion(multplicacion):
    lista = [0,1]
    while len(lista) < 100:
        #Toma en cuenta la diferencia del lapso anterior para calular la siguiente
        lista.append(lista[-1] + ((lista[-1]-lista[-2])*multplicacion))
        if int(lista[-2]) == int(lista[-1]):
            lista.pop(-2)

    return lista

#Esto genera una barra de XP en consola
def barraXp(xp,anteriorXp,siguienteXp, largo):
    linea = ""
    pocentaje = (xp-anteriorXp)/(siguienteXp-anteriorXp)
    

    for x in range(1, largo + 1):
        if x <= largo*pocentaje:
            linea += "⬛"
        else:
            linea += "⬜"

    print(linea)
