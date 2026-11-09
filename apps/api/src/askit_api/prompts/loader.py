"""Prompts are versioned files, never loose strings in code (rules, 17): a
change is a new file, and each answer records the version it used."""

from functools import cache
from importlib.resources import files


@cache
def load_prompt(version: str) -> str:
    """The text of `prompts/<version>.md`, e.g. load_prompt("answer.v1")."""
    return files("askit_api.prompts").joinpath(f"{version}.md").read_text(encoding="utf-8")
