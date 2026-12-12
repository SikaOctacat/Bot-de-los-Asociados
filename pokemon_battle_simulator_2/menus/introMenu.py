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
        global pagina
        nonlocal ctx
        pagina = (pagina + 1)%len(textos)
        embed = await intro(ctx,giveEmbed=True)

        #Declara el view nuevamente con los botones
        view = discord.ui.View()
        boton = discord.ui.Button(
            label="Siguiente",
            style= discord.ButtonStyle.green,
            custom_id="xd"
        )

        boton.callback = avanzar
        
        view.add_item(boton)

        await interaction.response.edit_message(embed=embed,view=view)
        
    boton.callback = avanzar

    view.add_item(boton)

    if giveEmbed:
        return embed

    await ctx.send(embed=embed,view=view)