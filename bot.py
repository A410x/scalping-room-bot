import discord
from discord import app_commands
from discord.ext import commands
from discord.ui import Button, View, Modal, TextInput

# ================== YOUR REAL IDs ==================
APPROVAL_CHANNEL_ID = 1494284139950772254   # Staff approval channel
TARGET_ROLE_ID = 738870746264371251         # Role to give on approval
APPROVER_ROLE_ID = 800688135897743361       # Moderator role that can approve
BUTTON_CHANNEL_ID = 938567536503574549      # Button channel

# ===================================================

intents = discord.Intents.default()
intents.members = True
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

@bot.event
async def on_ready():
    print(f"Bot is ready: {bot.user}")
    bot.add_view(RequestButtonView())
    print("Persistent button is ready!")

    # Fixed syncing
    try:
        print("Syncing commands...")
        synced = await bot.tree.sync()           # Global sync
        print(f"✅ Successfully synced {len(synced)} command(s) globally")
    except Exception as e:
        print(f"Sync error: {e}")

# ====================== MODAL (TikTok Popup) ======================
class TikTokModal(Modal, title="Role Request - TikTok"):
    tiktok = TextInput(
        label="Your TikTok Username or Link",
        placeholder="@yourusername or https://tiktok.com/@yourusername",
        required=True,
        style=discord.TextStyle.short
    )

    def __init__(self, user_id: int, guild_id: int):
        super().__init__()
        self.user_id = user_id
        self.guild_id = guild_id

    async def on_submit(self, interaction: discord.Interaction):
        approval_channel = bot.get_channel(APPROVAL_CHANNEL_ID)
        if not approval_channel:
            await interaction.response.send_message("❌ Approval channel not found.", ephemeral=True)
            return

        embed = discord.Embed(
            title="🎟 Role Request",
            description=f"**User:** <@{self.user_id}> (`{self.user_id}`)\n"
                        f"**Role:** <@&{TARGET_ROLE_ID}>\n"
                        f"**TikTok:** {self.tiktok.value}",
            color=discord.Color.blue()
        )
        embed.set_footer(text="Click buttons to approve or deny")

        view = ApproveView(self.user_id, self.guild_id)

        await approval_channel.send(embed=embed, view=view)
        await interaction.response.send_message("✅ Your request has been sent to moderators!", ephemeral=True)


# ====================== REQUEST BUTTON ======================
class RequestButtonView(View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Request Role", style=discord.ButtonStyle.green, custom_id="request_role_button")
    async def request_button(self, interaction: discord.Interaction, button: Button):
        modal = TikTokModal(interaction.user.id, interaction.guild.id)
        await interaction.response.send_modal(modal)


# ====================== APPROVE / DENY VIEW ======================
class ApproveView(View):
    def __init__(self, requester_id: int, guild_id: int):
        super().__init__(timeout=None)
        self.requester_id = requester_id
        self.guild_id = guild_id

    @discord.ui.button(label="✅ Approve", style=discord.ButtonStyle.green)
    async def approve(self, interaction: discord.Interaction, button: Button):
        if APPROVER_ROLE_ID not in [role.id for role in interaction.user.roles]:
            await interaction.response.send_message("❌ You don't have permission to approve.", ephemeral=True)
            return

        guild = bot.get_guild(self.guild_id)
        member = guild.get_member(self.requester_id)
        role = guild.get_role(TARGET_ROLE_ID)

        if member and role:
            await member.add_roles(role, reason="Role request approved")
            await interaction.response.edit_message(
                content=f"✅ **Approved by {interaction.user.mention}**\n{member.mention} now has the role!",
                embed=None, view=None
            )
            try:
                await member.send(f"🎉 Your role request was **approved** in {guild.name}!")
            except:
                pass
        else:
            await interaction.response.send_message("❌ Could not find member or role.", ephemeral=True)

    @discord.ui.button(label="❌ Deny", style=discord.ButtonStyle.red)
    async def deny(self, interaction: discord.Interaction, button: Button):
        if APPROVER_ROLE_ID not in [role.id for role in interaction.user.roles]:
            await interaction.response.send_message("❌ You don't have permission to deny.", ephemeral=True)
            return

        await interaction.response.edit_message(
            content=f"❌ **Denied by {interaction.user.mention}**",
            embed=None, view=None
        )


# ====================== SETUP BUTTON ======================
@bot.tree.command(name="setup_request_button", description="Post the permanent Request Role button")
async def setup_button(interaction: discord.Interaction):
    if not interaction.user.guild_permissions.administrator:
        await interaction.response.send_message("Only admins can use this command.", ephemeral=True)
        return

    channel = bot.get_channel(BUTTON_CHANNEL_ID)
    if not channel:
        await interaction.response.send_message("❌ Button channel ID is wrong or not set.", ephemeral=True)
        return

    embed = discord.Embed(
        title="Request Role",
        description="Click the button below and enter your TikTok to request the role.",
        color=discord.Color.green()
    )

    view = RequestButtonView()
    await channel.send(embed=embed, view=view)
    await interaction.response.send_message(f"✅ Button posted successfully in {channel.mention}", ephemeral=True)


# ====================== RUN THE BOT ======================
bot.run("MTQ5NDI3NzE3NzkzNDM0ODMyOA.G0vYru.YPcdF8XHVChFKShMt6jlTA4McXJ6NPpHO7x9Uc")