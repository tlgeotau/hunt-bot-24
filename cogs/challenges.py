from src.config import config

from datetime import datetime
from zoneinfo import ZoneInfo
import discord
from discord.ext import commands
from discord import app_commands
from discord.ui import View, view, Button, button

from src.queries.challenge import (
    get_challenge,
    get_challenges,
    get_challenges_with_status,
    get_all_challenges,
    create_challenge_submission,
    update_challenge_status
)

from src.queries.player import get_player
from src.queries.team import (
    get_team,
    get_team_members,
    increase_puzzles_solved,
    increase_hints_used,
)

from src.utils.decorators import in_team_channel
from src.context.team import check_if_max_hints, get_next_hint_time


EXEC_ID = config["EXEC_ID"]

HUNT_START_TIME: datetime = config["HUNT_START_TIME"]

class JuryView(View):
    def __init__(self, team_name, challenge_id, challenge_embed):
        super().__init__(timeout=None)
        self.team_name = team_name

        self.challenge_id = challenge_id
        self.challenge_embed = challenge_embed

    @button(
        label="Accept",
        style=discord.ButtonStyle.blurple,
    )
    async def prev_button(self, interaction: discord.Interaction, button: Button):
        await interaction.response.defer()

        await update_challenge_status(self.team_name, self.challenge_id, 'accepted')

        self.challenge_embed.add_field(name="Accepted!", value=f"Accepted by {interaction.user}")

        await interaction.followup.edit_message(
            message_id=interaction.message.id, embed=self.challenge_embed, view=None
        )
        team = await get_team(self.team_name)
        await interaction.client.get_channel(team.text_channel_id).send(
            f"Your submission for the challenge {self.challenge_id} has been accepted!"
        )


    @button(
        label="Decline",
        style=discord.ButtonStyle.blurple,
    )
    async def next_button(self, interaction: discord.Interaction, button: Button):
        await interaction.response.defer()

        await update_challenge_status(self.team_name, self.challenge_id, 'rejected')

        self.challenge_embed.add_field(name="Declined", value=f"Declined by {interaction.user}")

        await interaction.followup.edit_message(
            message_id=interaction.message.id, embed=self.challenge_embed, view=None
        )
        team = await get_team(self.team_name)
        await interaction.client.get_channel(team.text_channel_id).send(
            f"Your submission for the challenge {self.challenge_id} has been declined (pls try again)"
        )


class Challenge(commands.GroupCog):
    def __init__(self, bot):
        self.bot = bot

    

    @app_commands.command(name="submit", description="Submit your challenge task")
    @in_team_channel
    async def submit_answer(
        self, interaction: discord.Interaction, challenge_id: str, challenge_submission: str
    ):
        await interaction.response.defer()

        if datetime.now(tz=ZoneInfo("Australia/Sydney")) < HUNT_START_TIME:
            return await interaction.followup.send(
                "The hunt has not started yet :pensive:"
            )

        challenge_id = challenge_id.upper()
        challenge = await get_challenge(challenge_id)
        player = await get_player(interaction.user.id)

        if not challenge:
            return await interaction.followup.send(
                "No challenge with the corresponding ID exists!"
            )
        correct_submissions = await get_challenges_with_status(
            player.team_name, 'accepted'
        )

        if any([submission.challenge_id == challenge_id for submission in correct_submissions]):
            return await interaction.followup.send(
                "You have already completed this challenge!"
            )
        
        pending_submissions = await get_challenges_with_status(
            player.team_name, 'unmarked'
        )

        if any([challenge_id == submission.challenge_id for submission in pending_submissions]):
            return await interaction.followup.send(
                "You already have a pending submission for this challenge! Please wait for verification."
            )
        
        await create_challenge_submission(
            challenge_id,
            player.team_name,
            datetime.now(tz=ZoneInfo("Australia/Sydney")),
            challenge_submission)
        
        challenge_embed = discord.Embed(
            colour=discord.Color.dark_purple(),
            title=f"Challenge submission from {interaction.channel.mention}",
            description=f"**Challenge Name:** {challenge.challenge_name}",
        )

        challenge_embed.add_field(name="Submission", value=challenge_submission)

        await interaction.client.get_channel(config["CHALLENGE_CHANNEL_ID"]).send(
            embed=challenge_embed, view=JuryView(player.team_name, challenge.challenge_id, challenge_embed)
        )

        return await interaction.followup.send("Thank you for submission! We will take a look shortly :>")
    

    @app_commands.command(name="list", description="List the available challenges")
    @in_team_channel
    async def list_puzzles(self, interaction: discord.Interaction):
        await interaction.response.defer()

        if datetime.now(tz=ZoneInfo("Australia/Sydney")) < HUNT_START_TIME:
            return await interaction.followup.send(
                "The hunt has not started yet :pensive:"
            )

        player = await get_player(interaction.user.id)
        # puzzles = await get_accessible_puzzles(player.team_name)
        challenges = await get_challenges()
        embed = discord.Embed(title="Challenges", color=discord.Color.greyple())

        challenge_ids = []
        challenge_name_links = []
        challenge_statuses = []

        done = await get_challenges_with_status(
            player.team_name, 'accepted'
        )

        pending = await get_challenges_with_status(
            player.team_name, 'unmarked'
        )

        rejected = await get_challenges_with_status(
            player.team_name, 'rejected'
        )

        for challenge in challenges:
            
            challenge_ids.append(challenge.challenge_id)
            challenge_name_links.append(challenge.challenge_definition)
            # TODO change
            if any([challenge_submission.challenge_id == challenge.challenge_id for challenge_submission in done]):
                challenge_statuses.append(":white_check_mark:")
            elif any([challenge_submission.challenge_id == challenge.challenge_id for challenge_submission in pending]):
                challenge_statuses.append(":hourglass:")
            elif any([challenge_submission.challenge_id == challenge.challenge_id for challenge_submission in rejected]):
                challenge_statuses.append(":negative_squared_cross_mark:")
            else:
                challenge_statuses.append(":question:")

        embed.add_field(name="ID", value="\n".join(challenge_ids), inline=True)
        embed.add_field(name="Challenges", value="\n".join(challenge_name_links), inline=True)
        embed.add_field(name="Status", value="\n".join(challenge_statuses), inline=True)
        await interaction.followup.send(embed=embed)

async def setup(bot: commands.Bot):
    await bot.add_cog(Challenge(bot))
