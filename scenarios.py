from collections.abc import Callable

from diplomacy import Game


_SCENARIO_REGISTRY: dict[str, Callable[..., Game]] = {}


def register_scenario(name: str) -> Callable[[Callable[..., Game]], Callable[..., Game]]:
    """Decorator that registers a scenario factory under *name*."""

    def decorator(factory: Callable[..., Game]) -> Callable[..., Game]:
        _SCENARIO_REGISTRY[name] = factory
        return factory

    return decorator


@register_scenario("wwi_two_player")
def wwi_two_player(
    entente_player: str, central_player: str, italy_controller: str | None = None
):
    """Return the 1914 two-player scenario.

    The returned :class:`~diplomacy.Game` keeps all seven standard powers so that
    downstream agent configuration decides which bloc controls each power. The
    ``italy_controller`` argument is reserved for external logic that may flip
    Italy from neutral control later in the match.
    """
    game = Game(variant="standard", start_year=1914)
    return game


def standard_game_template() -> Game:
    """Return a default Diplomacy game instance."""
    return Game()


@register_scenario("five_player_scenario")
def five_player_scenario() -> Game:
    """Return a standard game annotated for five active players and two neutrals."""
    game = standard_game_template()
    game.set_metadata(
        "description",
        "Standard game, to be configured for 5 active players and 2 neutrals via agent types.",
    )
    return game


@register_scenario("six_player_scenario")
def six_player_scenario() -> Game:
    """Return a standard game annotated for six active players and one neutral."""
    game = standard_game_template()
    game.set_metadata(
        "description",
        "Standard game, to be configured for 6 active players and 1 neutral via agent types.",
    )
    return game


SCENARIO_REGISTRY: dict[str, Callable[..., Game]] = _SCENARIO_REGISTRY
