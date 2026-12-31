import pytest

from h3lens.parser import snapshot
from h3lens.parser.errors import DecodeError
from h3lens.parser.hero_state import CandidatePlayerHeroes
from h3lens.parser.player_state import CandidatePlayerState
from h3lens.parser.resources import Resources


@pytest.mark.parametrize("hero_index", [0, 1])
def test_candidate_snapshot(
    monkeypatch: pytest.MonkeyPatch, hero_index: int
) -> None:
    player = CandidatePlayerState(0, Resources(1, 2, 3, 4, 5, 6, 7))
    heroes = CandidatePlayerHeroes(hero_index, None, ())
    monkeypatch.setattr(snapshot, "decode_candidate_player_state", lambda data: player)
    monkeypatch.setattr(snapshot, "decode_candidate_player_heroes", lambda data: heroes)
    if hero_index:
        with pytest.raises(DecodeError, match="indices disagree"):
            snapshot.decode_candidate_snapshot(b"")
    else:
        assert snapshot.decode_candidate_snapshot(b"") == snapshot.CandidateSnapshot(
            player, heroes
        )


def test_decoder_error_propagates() -> None:
    with pytest.raises(DecodeError):
        snapshot.decode_candidate_snapshot(b"")
