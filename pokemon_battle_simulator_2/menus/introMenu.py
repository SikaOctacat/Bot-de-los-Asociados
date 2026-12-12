from funciones import *

pagina = 0
textos = [
    "Hola",
    "Bienvenido!",
    "Que",
    "Ayuda",
    "Me quedo sin texto XD",
    "Es que, si me quedo sin texto...",
    "Uhmmm",
    "Bueno, es todo",
    "Adios",
    "Te amo mamá"
]

async def intro(ctx:commands.Context,giveEmbed=False):
    embed = discord.Embed(title="Waos",description=textos[pagina],color=0xC800FF)

    view = discord.ui.View()
    boton = discord.ui.Button(
        label="Siguiente",
        style= discord.ButtonStyle.green,
        custom_id="xd"
    )

    #Hace unos calculos para saber que boton mostrar
    async def avanzar(interaction:discord.Interaction):
        await interaction.response.defer()
        global pagina
        nonlocal ctx,view
        pagina = (pagina + 1)%len(textos)
        embed = await intro(ctx,giveEmbed=True)

        await interaction.response.edit_message(embed=embed,view=view)
    boton.callback = avanzar

    view.add_item(boton)

    if giveEmbed:
        return embed

    await ctx.send(embed=embed,view=view)