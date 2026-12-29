from pathlib import Path
from dialogue_dynamics.analyzer import analyze, parse_srt


def test_sample_transcript_parses_and_counts():
    path = Path(__file__).parents[1] / "data/sample_meetings/product_planning.srt"
    turns = parse_srt(path)
    result = analyze(turns)
    assert len(turns) == 7
    assert result["overview"]["speaker_count"] == 3
    assert result["overview"]["word_count"] > 0
    assert result["interaction_signals"]["question_turns"] == 2


def test_empty_input_rejected():
    try:
        analyze([])
    except ValueError as exc:
        assert "No transcript turns" in str(exc)
    else:
        raise AssertionError("Expected ValueError")
