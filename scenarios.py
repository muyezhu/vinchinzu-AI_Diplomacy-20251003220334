from typing import Dict, Callable
from diplomacy import Game

SCENARIO_REGISTRY: Dict[str, Callable[..., Game]] = {}


def register_scenario(name: str):
    """Decorator to register a scenario factory."""

    def decorator(func: Callable[..., Game]):
        SCENARIO_REGISTRY[name] = func
        return func

    return decorator


@register_scenario("wwi_two_player")
def wwi_two_player(
    entente_player: str, central_player: str, italy_controller: str | None = None
):
    """
    Returns a Game object in the 1914 two‑player variant.

    - `entente_player` controls England, France, Russia
    - `central_player` controls Austria, Germany, Turkey
    - Italy is neutral until Spring 1915 (coin flip not done here)

    The `set_owner` logic has been removed from this factory. The AgentManager
    is now responsible for mapping bloc agent IDs (like `entente_player`) to
    the standard powers they control. This function now only sets up the
    initial game state and metadata.
    """
    game = Game(variant="standard", start_year=1914)
    game.note = f"WWI Two-Player Scenario: {entente_player} (ENG,FRA,RUS) vs {central_player} (AUS,GER,TUR). Italy controlled by {italy_controller if italy_controller else 'Neutral'}."
    game.win = 24
    return game


def standard_game_template():  # Helper if common logic arises
    """Returns a standard game instance."""
    return Game()  # Variant "standard" is default


@register_scenario("five_player_scenario")
def five_player_scenario():
    """
    Game setup for 5 active players.
    This function primarily serves as a named factory.
    The actual designation of neutral powers is handled by agent type assignments
    based on presets or command-line arguments.
    Returns a standard game instance.
    """
    game = standard_game_template()
    game.note = "Standard game, to be configured for 5 active players and 2 neutrals via agent types."
    return game


@register_scenario("six_player_scenario")
def six_player_scenario():
    """
    Game setup for 6 active players.
    Similar to five_player_scenario, actual agent setup is external.
    Returns a standard game instance.
    """
    game = standard_game_template()
    game.note = "Standard game, to be configured for 6 active players and 1 neutral via agent types."
    return game
