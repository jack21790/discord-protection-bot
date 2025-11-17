import discord
from discord.ext import commands

# ---------- CONFIGURAÇÕES ----------
OWNER_ID = 303975422591238145  # seu ID
TOKEN = "COLOQUE_SEU_TOKEN_AQUI"
INTENTS = discord.Intents.all()

bot = commands.Bot(command_prefix="!", intents=INTENTS)

# Variável que ativa/desativa a proteção
protecao_ativa = False


# ---------- EVENTO: DONO ENTRA/SAI DO VOICE ----------
@bot.event
async def on_voice_state_update(member, before, after):
    global protecao_ativa

    # Dono entrou em um canal
    if member.id == OWNER_ID and after.channel is not None:
        protecao_ativa = True
        print("[Proteção] Ativada — dono entrou no voice.")

    # Dono saiu de todos os canais
    if member.id == OWNER_ID and after.channel is None:
        protecao_ativa = False
        print("[Proteção] Desativada — dono saiu do voice.")


# -------- PROTEÇÃO CONTRA MUTE / DEAF ----------
@bot.event
async def on_member_update(before, after):
    global protecao_ativa
    if not protecao_ativa:
        return

    # Proteção só se for o dono
    if after.id != OWNER_ID:
        return

    # Se alguém tentar mutar o dono
    if before.voice and after.voice:
        # Unmute forçado
        if before.voice.mute != after.voice.mute:
            await after.edit(mute=False)
            print("[Proteção] Evitei Mute no dono.")

        # Undeaf forçado
        if before.voice.deaf != after.voice.deaf:
            await after.edit(deafen=False)
            print("[Proteção] Evitei Deaf no dono.")


# -------- PROTEÇÃO CONTRA MOVE / DISCONNECT -----------
@bot.event
async def on_voice_state_update(member, before, after):
    global protecao_ativa

    # Herdamos a lógica do evento acima, precisamos repetir o block inicial
    if member.id == OWNER_ID and after.channel is not None:
        protecao_ativa = True
        print("[Proteção] Ativada — dono entrou no voice.")

    if member.id == OWNER_ID and after.channel is None:
        protecao_ativa = False
        print("[Proteção] Desativada — dono saiu do voice.")

    # Se a proteção não estiver ativa, nada é bloqueado
    if not protecao_ativa:
        return

    # Se alguém tentou mover/desconectar o dono
    if member.id == OWNER_ID:
        # Caso tenha tentado mover ele para canal None (disconnect)
        if after.channel is None and before.channel is not None:
            # Bot reconecta automaticamente
            try:
                # Tentamos recolocar o dono no canal original
                await member.edit(voice_channel=before.channel)
                print("[Proteção] Evitei Disconectar o dono.")
            except:
                pass

        # Caso tenha movido para outro canal
        if after.channel is not None and before.channel is not None:
            if after.channel.id != before.channel.id:
                try:
                    # Voltamos o dono para o canal original
                    await member.edit(voice_channel=before.channel)
                    print("[Proteção] Evitei Move no dono.")
                except:
                    pass


# --------------- INÍCIO DO BOT ---------------
bot.run(TOKEN)
