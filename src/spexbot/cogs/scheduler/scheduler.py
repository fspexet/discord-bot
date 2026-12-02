import logging
import shutil
import time
from pathlib import Path

import discord
from discord import app_commands
from discord.ext import commands, tasks

from spexbot.bot import SpexBot

from .modals import ScheduleModal
from .storage import channels, schedule

logger = logging.getLogger(__name__)


class Scheduler(commands.Cog):
    """Allows users to schedule messages cross channels and guilds"""

    def __init__(self, bot: SpexBot):
        self.bot = bot
        self.config = bot.config
        self.database_path = bot.database_path
        self.admin_guild = discord.Object(id=bot.admin_guild_id)

        self.schedule_ctx_menu = app_commands.ContextMenu(
            name="Schemalägg meddelande",   # max 32 characters
            callback=self.schedule_message,
        )

    async def cog_load(self):
        self.bot.tree.add_command(self.schedule_ctx_menu, guild=self.admin_guild)

        interrupted = await schedule.fail_interrupted(self.database_path)
        if interrupted:
            logger.warning("Marked %d interrupted message(s) as failed.", interrupted)

        self.send_due.start()
        self.purge.start()

    async def cog_unload(self):
        self.bot.tree.remove_command(
            self.schedule_ctx_menu.name,
            type=self.schedule_ctx_menu.type,
            guild=self.admin_guild
        )

        self.send_due.cancel()
        self.purge.cancel()

    async def schedule_message(
        self, interaction: discord.Interaction, message: discord.Message
    ) -> None:
        tz, default_channel_id = (
            "Europe/Stockholm",
            None,
        )  # TODO: Make this not hard coded

        ids = await channels.get_saved_destination_ids(self.database_path)

        # Make sure the user's default channel is always offered, even if it isn't recent
        if default_channel_id is not None and default_channel_id not in ids:
            ids = [default_channel_id, *ids[:24]]

        destinations: list[discord.TextChannel | discord.Thread] = []
        for channel_id in ids:
            channel = self.bot.get_channel(channel_id)
            if (
                isinstance(channel, (discord.TextChannel, discord.Thread))
                and channel.permissions_for(channel.guild.me).send_messages
            ):
                destinations.append(channel)

        await interaction.response.send_modal(
            ScheduleModal(message, tz, destinations, default_channel_id, self.database_path)
        )

    @tasks.loop(seconds=30)
    async def send_due(self):
        try:
            due = await schedule.claim_due(self.database_path, int(time.time()))
        except Exception:
            logger.exception("Could not claim due scheduled messages")
            return

        for message in due:
            await self._deliver(message)

    @send_due.before_loop
    async def _before_send_due(self):
        await self.bot.wait_until_ready()

    async def _deliver(self, m: schedule.ScheduledMessage):
        try:
            channel = self.bot.get_channel(m.dest_channel_id) or await self.bot.fetch_channel(m.dest_channel_id)
            if not isinstance(channel, (discord.TextChannel, discord.Thread)):
                raise TypeError(f"Channel {m.dest_channel_id} can't receive messages")

            files = [discord.File(a.local_path, filename=a.filename) for a in m.attachments]

            await channel.send(
                content=m.content or None,
                files=files,
            )
        except Exception as exc:
            logger.exception("Failed to send scheduled message %s", m.id)
            await schedule.mark_failed(
                self.database_path, m.id, f"{type(exc).__name__}: {exc}"
            )
            return # keep files on disc if failure occurs

        await schedule.mark_sent(self.database_path, m.id)
        self._remove_files(m)

    @staticmethod
    def _remove_files(m: schedule.ScheduledMessage) -> None:
        # Files related to a message live in their own uuid folder
        for folder in {Path(a.local_path).parent for a in m.attachments}:
            shutil.rmtree(folder, ignore_errors=True)

    @tasks.loop(hours=24)
    async def purge(self):
        now = int(time.time())
        files = await schedule.purge_old(
            self.database_path,
            sent_older_than=now - 30 * 86400,
            failed_older_than=now - 90 * 86400,
        )
        for folder in {Path(f.local_path).parent for f in files}:
            shutil.rmtree(folder, ignore_errors=True)

    @purge.before_loop
    async def _before_purge(self):
        await self.bot.wait_until_ready()


async def setup(bot: SpexBot):
    await bot.add_cog(Scheduler(bot))
