from typing import Callable, Dict
from diplomacy import Game


def wwi_two_player(
    entente_player: str, central_player: str, italy_controller: str | None = None
):
    """
    Returns a Game object in the 1914 two‑player variant:
      • entente_player controls England, France, Russia
      • central_player controls Austria, Germany, Turkey
      • Italy is neutral until Spring 1915 (coin flip not done here)
    
    Note: The actual power ownership mapping is handled by AgentManager.
    This factory creates the base game structure with metadata.
    The bloc controllers (e.g., "ENTENTE_BLOC", "CENTRAL_BLOC") are passed
    as identifiers that the AgentManager will use to create the appropriate
    BlocLLMAgent instances that control multiple standard powers.
    """
    game = Game(variant="standard", start_year=1914)  # Standard game has all 7 powers
    
    # The game.powers.keys() will still be E,F,R,A,G,T,I.
    # AgentManager will create agents for entente_player, central_player, and NEUTRAL_ITALY.
    # These names (e.g., "ENTENTE_BLOC") are passed as "player_identifier" to AgentManager
    # and then become keys in agent_configurations.
    # The BlocLLMAgent itself knows which standard powers it controls.
    
    return game


def standard_game_template():  # Helper if common logic arises
    """Returns a standard game instance."""
    return Game()  # Variant "standard" is default


def five_player_scenario():
    """
    Game setup for 5 active players.
    This function primarily serves as a named factory.
    The actual designation of neutral powers is handled by agent type assignments
    based on presets or command-line arguments.
    Returns a standard game instance.
    """
    game = standard_game_template()
    game.set_metadata(
        "description",
        "Standard game, to be configured for 5 active players and 2 neutrals via agent types.",
    )
    return game


def six_player_scenario():
    """
    Game setup for 6 active players.
    Similar to five_player_scenario, actual agent setup is external.
    Returns a standard game instance.
    """
    game = standard_game_template()
    game.set_metadata(
        "description",
        "Standard game, to be configured for 6 active players and 1 neutral via agent types.",
    )
    return game


# Scenario Registry System
SCENARIO_REGISTRY: Dict[str, Callable[..., Game]] = {}


def register_scenario(name: str):
    """
    Decorator to register a scenario factory function.
    
    Usage:
        @register_scenario("my_scenario")
        def my_scenario_factory(...) -> Game:
            ...
    
    The registered name can then be used in GameConfig as game_factory_path.
    """
    def decorator(func: Callable[..., Game]) -> Callable[..., Game]:
        SCENARIO_REGISTRY[name] = func
        return func
    return decorator


# Register all available scenarios
register_scenario("wwi_two_player")(wwi_two_player)
register_scenario("standard")(standard_game_template)
register_scenario("five_player")(five_player_scenario) 
register_scenario("six_player")(six_player_scenario)


def get_scenario(name: str) -> Callable[..., Game]:
    """
    Retrieve a registered scenario factory by name.
    
    Args:
        name: The registered name of the scenario
        
    Returns:
        The scenario factory function
        
    Raises:
        ValueError: If the scenario name is not registered
    """
    if name not in SCENARIO_REGISTRY:
        available = ", ".join(sorted(SCENARIO_REGISTRY.keys()))
        raise ValueError(
            f"Unknown scenario '{name}'. Available scenarios: {available}"
        )
    return SCENARIO_REGISTRY[name]


def list_scenarios() -> list[str]:
    """Return a list of all registered scenario names."""
    return sorted(SCENARIO_REGISTRY.keys())