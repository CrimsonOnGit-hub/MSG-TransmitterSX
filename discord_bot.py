import discord
from discord.ext import commands
import asyncio
import socket
import json

# Configuration
DISCORD_TOKEN = 'YOUR_DISCORD_BOT_TOKEN'
UNITY_HOST = 'localhost'
UNITY_PORT = 25001

# Set up Discord bot with slash commands
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix='/', intents=intents)

# Socket to communicate with Unity
unity_socket = None

def send_to_unity(message):
    """Send message to Unity via TCP socket"""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(5)
        sock.connect((UNITY_HOST, UNITY_PORT))
        
        # Send JSON data
        data = json.dumps({'message': message})
        sock.sendall(data.encode('utf-8'))
        sock.close()
        return True
    except Exception as e:
        print(f"Error sending to Unity: {e}")
        return False

@bot.event
async def on_ready():
    print(f'{bot.user} has connected to Discord!')
    print(f'Bot is ready to send messages to Unity at {UNITY_HOST}:{UNITY_PORT}')
    
    # Sync slash commands
    try:
        synced = await bot.tree.sync()
        print(f"Synced {len(synced)} command(s)")
    except Exception as e:
        print(f"Failed to sync commands: {e}")

@bot.tree.command(name="gamesend", description="Send a message to the game")
async def gamesend(interaction: discord.Interaction, message: str):
    """Slash command to send message to Unity game"""
    success = send_to_unity(message)
    
    if success:
        await interaction.response.send_message(f"✅ Sent to game: `{message}`", ephemeral=True)
    else:
        await interaction.response.send_message("❌ Failed to send message to game. Is Unity running?", ephemeral=True)

# Alternative: Text command version (if you prefer ! prefix)
@bot.command(name='gamesend')
async def gamesend_text(ctx, *, message: str):
    """Text command version: !gamesend your message here"""
    success = send_to_unity(message)
    
    if success:
        await ctx.send(f"✅ Sent to game: `{message}`")
    else:
        await ctx.send("Failed to send message to game. Is Unity running?")

if __name__ == "__main__":
    print("Starting Discord bot...")
    print("Make sure to:")
    print("1. Replace YOUR_DISCORD_BOT_TOKEN_HERE with your actual bot token")
    print("2. Have Unity running with the UnityMessageReceiver script attached")
    print("3. Install required packages: pip install discord.py")
    bot.run(DISCORD_TOKEN)