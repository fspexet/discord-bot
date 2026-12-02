import re
from dataclasses import dataclass

import discord


@dataclass
class Resolved:
    content: str
    users: list[discord.Member]
    roles: list[discord.Role]
    ambiguous: list[str]

def resolve_mentions(content: str, guild: discord.Guild) -> Resolved:
    # name (casefolded) -> {id: target}; more than one entry means ambiguous
    index: dict[str, dict[int, discord.Role | discord.Member]] = {}
    for role in guild.roles:
        if not role.is_default():
            index.setdefault(role.name.casefold(), {})[role.id] = role
    for member in guild.members:
        for name in (member.display_name, member.name, member.global_name):
            if name:
                index.setdefault(name.casefold(), {})[member.id] = member

    index.pop("everyone", None)
    index.pop("here", None)
    if not index:
        return Resolved(content, [], [], [])

    names = sorted(index, key=len, reverse=True)
    pattern = re.compile(
        r"(?<![\w<@])@(" + "|".join(map(re.escape, names)) + r")(?!\w)",
        re.IGNORECASE,
    )

    users: dict[int, discord.Member] = {}
    roles: dict[int, discord.Role] = {}
    ambiguous: list[str] = []

    def replace(match: re.Match[str]) -> str:
        hits = index.get(match.group(1).casefold(), {})
        if len(hits) != 1:
            if hits:
                ambiguous.append(match.group(0))
            return match.group(0)
        target = next(iter(hits.values()))
        if isinstance(target, discord.Role):
            roles[target.id] = target
        else:
            users[target.id] = target
        return target.mention

    return Resolved(
        pattern.sub(replace, content),
        list(users.values()),
        list(roles.values()),
        ambiguous
    )
