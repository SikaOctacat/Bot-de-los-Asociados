from funciones import *

pagina = 0
textos = [
    "Hola",
    "Bienenvenido!",
    "Que",
    "Ayuda",
    "Me quedo sin texto XD",
    "Es que, si me quedo sin texto...",
    "Uhmmm",
    "Bueno, es todo",
    "Adios",
    "Te amo mamá"
]

async def intro(interaction:discord.Interaction=None,ctx:commands.Context=None):
    global pagina
    if interaction:
        pagina = (pagina+1)%len(textos)

    embed = discord.Embed(title="Waos",description=textos[pagina])

    view = discord.ui.View()
    boton = discord.ui.Button(
        label="Siguiente",
        style= discord.ButtonStyle.green,
        custom_id="xd"
    )

    boton.callback = intro

    view.add_item(boton)

    await ctx.send(embed=embed,view=view)