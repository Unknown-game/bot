import discord
from discord.ext import commands

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix='!', intents=intents)

CANAL_JOGOS = '『💻』jogos-pc'  # nome exato do canal

# MODAL
class JogoModal(discord.ui.Modal, title='Pesquisar Jogo'):
    nome_do_jogo = discord.ui.TextInput(
        label='Nome do jogo',
        placeholder='Digite o nome do jogo para pesquisar',
        required=True,
        max_length=100,
    )

    def __init__(self, canal_id):
        super().__init__()
        self.canal_id = canal_id

    async def on_submit(self, interaction: discord.Interaction):
        canal = interaction.guild.get_channel(self.canal_id)
        if not canal:
            await interaction.response.send_message("Canal de pesquisa não encontrado.", ephemeral=True)
            return

        nome = self.nome_do_jogo.value.lower()
        mensagem_encontrada = None

        async for mensagem in canal.history(limit=1000):
            if nome in mensagem.content.lower():
                mensagem_encontrada = mensagem
                break

        if mensagem_encontrada:
            await interaction.response.send_message(
                f"🔗 Jogo encontrado: {mensagem_encontrada.jump_url}", ephemeral=True
            )
        else:
            await interaction.response.send_message(
                f"Nenhuma mensagem sobre **{self.nome_do_jogo.value}** foi encontrada no canal {canal.mention}.",
                ephemeral=True
            )


# VIEW COM BOTÃO
class PainelView(discord.ui.View):
    def __init__(self, canal_id):
        super().__init__(timeout=None)
        self.canal_id = canal_id

    @discord.ui.button(label='🔍 Pesquisar Jogo', style=discord.ButtonStyle.primary, custom_id='botao_pesquisar_jogo')
    async def pesquisar_jogo(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(JogoModal(self.canal_id))


# COMANDO DE PAINEL
@bot.command(name='painel')
async def painel(ctx):
    canal = discord.utils.get(ctx.guild.text_channels, name=CANAL_JOGOS)
    if not canal:
        await ctx.send(f"Canal '{CANAL_JOGOS}' não encontrado.")
        return

    embed = discord.Embed(
        title='🕹️ Bem-vindo ao Unknown Games!',
        description=(
            '🔎 O seu buscador de jogos dentro do Discord.\n\n'
            '💡 Como usar:\n'
            '1️⃣ Clique no botão abaixo pra iniciar a busca.\n'
            '2️⃣ Envie o nome do jogo que você quer encontrar (mesmo com erro, a IA entende).\n'
            '3️⃣ O bot vai te mandar o link rapidinho!\n\n'
            '⚠️ Observações:\n'
            'O bot pesquisa direto do nosso servidor.\n\n'

        ),
        color=discord.Color.blue()
    )
    embed.set_image(url='https://i.pinimg.com/736x/77/fa/87/77fa8766553027e91d3ca926e4488de1.jpg')

    view = PainelView(canal.id)
    await ctx.send(embed=embed, view=view)


# REGISTRAR VIEW PERSISTENTE
@bot.event
async def on_ready():
    print(f'🤖 Bot conectado como {bot.user}')
    for guild in bot.guilds:
        canal = discord.utils.get(guild.text_channels, name=CANAL_JOGOS)
        if canal:
            bot.add_view(PainelView(canal.id))  # garante que o botão funcione após restart


# Substitua 'SEU_TOKEN_AQUI' pelo token real do seu bot
bot.run('MTQwMjQ0Mzg4MzM1ODU4OTA2OA.GMCXVV.HkjR_b54WDvGhM-cwSznfTQmc1PHtgez61gZ7E')
