from funciones import *

async def intro(ctx:commands.Context,interaction:discord.Interaction=None):
    await responderMensaje(ctx,f"Esto es una prueba {ctx.author.name}!")