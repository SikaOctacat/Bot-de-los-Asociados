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

async def intro(ctx:commands.Context):
    embed = discord.Embed(title="Waos",description=textos[pagina],color=0xC800FF)

    view = discord.ui.View()
    boton = discord.ui.Button(
        label="Siguiente",
        style= discord.ButtonStyle.green,
        custom_id="xd"
    )

    async def avanzar(interaction):
        global pagina
        nonlocal ctx
        pagina = (pagina + 1)%len(textos)
        await intro(ctx)
    boton.callback = avanzar

    view.add_item(boton)

    await ctx.send(embed=embed,view=view)