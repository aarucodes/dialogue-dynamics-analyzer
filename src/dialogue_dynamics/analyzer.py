from __future__ import annotations

import re
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable


@dataclass(frozen=True)
class Turn:
    index: int
    start_seconds: float
    end_seconds: float
    speaker: str
    text: str


_TIME = re.compile(r"(?P<h>\d{2}):(?P<m>\d{2}):(?P<s>\d{2}),(?P<ms>\d{3})")
_SPEAKER = re.compile(r"^\s*([^:]{1,60}):\s*(.*)$")


def _seconds(value: str) -> float:
    match = _TIME.search(value)
    if not match:
        raise ValueError(f"Invalid SRT timestamp: {value!r}")
    h, m, s, ms = (int(match.group(k)) for k in ("h", "m", "s", "ms"))
    return h * 3600 + m * 60 + s + ms / 1000


def parse_srt(path: str | Path) -> list[Turn]:
    """Parse a simple speaker-labelled SRT. Unlabelled cues become Speaker N."""
    raw = Path(path).read_text(encoding="utf-8-sig")
    blocks = re.split(r"\n\s*\n", raw.strip())
    turns: list[Turn] = []
    for block in blocks:
        lines = [line.strip() for line in block.splitlines() if line.strip()]
        time_line = next((line for line in lines if "-->" in line), None)
        if time_line is None:
            continue
        before, after = time_line.split("-->", 1)
        start, end = _seconds(before), _seconds(after)
        cue_lines = lines[lines.index(time_line) + 1:]
        text = " ".join(cue_lines).strip()
        if not text:
            continue
        match = _SPEAKER.match(text)
        if match:
            speaker, utterance = match.group(1).strip(), match.group(2).strip()
        else:
            speaker, utterance = f"Speaker {len(turns) + 1}", text
        turns.append(Turn(len(turns), start, max(start, end), speaker, utterance))
    return turns


ACK = re.compile(r"\b(thanks|thank you|got it|understood|that makes sense|good point|i hear you|agreed|makes sense)\b", re.I)
_ENCOURAGE = re.compile(r"\b(we can|you can|let's|keep going|good work|nice work|well done|i'm confident|you've got this)\b", re.I)
_FEEDBACK = re.compile(r"\b(specifically|because|for example|the reason|next time|could you|suggest|recommend|consider|the issue is)\b", re.I)
_QUESTION = re.compile(r"\?\s*$")
_ACTION = re.compile(r"\b(i will|we will|you will|let's|action item|by (monday|tuesday|wednesday|thursday|friday|tomorrow|next week)|i'll|we'll)\b", re.I)


def _share(count: int, total: int) -> float:
    return round(100 * count / total, 1) if total else 0.0


def analyze(turns: Iterable[Turn]) -> dict:
    turns = list(turns)
    if not turns:
        raise ValueError("No transcript turns found. Check the SRT format and speaker labels.")
    speakers = Counter(t.speaker for t in turns)
    words = Counter()
    for t in turns:
        words[t.speaker] += len(re.findall(r"\b[\w'-]+\b", t.text))
    total_words = sum(words.values())
    total_duration = max(t.end_seconds for t in turns) - min(t.start_seconds for t in turns)
    total_duration = max(total_duration, 1.0)
    acknowledgements = sum(bool(ACK.search(t.text)) for t in turns)
    encouragements = sum(bool(_ENCOURAGE.search(t.text)) for t in turns)
    specific_feedback = sum(bool(_FEEDBACK.search(t.text)) for t in turns)
    questions = sum(bool(_QUESTION.search(t.text)) for t in turns)
    action_oriented = sum(bool(_ACTION.search(t.text)) for t in turns)
    gaps = [max(0.0, turns[i].start_seconds - turns[i-1].end_seconds) for i in range(1, len(turns))]
    by_speaker = []
    for speaker, count in speakers.most_common():
        by_speaker.append({
            "speaker": speaker,
            "turns": count,
            "turn_share_pct": _share(count, len(turns)),
            "words": words[speaker],
            "word_share_pct": _share(words[speaker], total_words),
        })
    sorted_shares = sorted((v / total_words for v in words.values()), reverse=True) if total_words else []
    hhi = sum(v * v for v in sorted_shares)
    return {
        "overview": {
            "turn_count": len(turns), "speaker_count": len(speakers),
            "duration_seconds": round(total_duration, 1), "word_count": total_words,
            "words_per_minute": round(total_words / (total_duration / 60), 1),
        },
        "participation": {
            "speakers": by_speaker,
            "top_speaker_word_share_pct": round((sorted_shares[0] * 100), 1) if sorted_shares else 0,
            "word_share_concentration_hhi": round(hhi, 3),
        },
        "interaction_signals": {
            "acknowledgement_turns": acknowledgements,
            "acknowledgement_turn_share_pct": _share(acknowledgements, len(turns)),
            "encouragement_turns": encouragements,
            "specific_feedback_turns": specific_feedback,
            "question_turns": questions,
            "action_oriented_turns": action_oriented,
            "mean_gap_between_turns_seconds": round(sum(gaps) / len(gaps), 1) if gaps else 0,
        },
        "turns": [asdict(t) for t in turns],
        "limitations": [
            "Text-pattern signals are heuristic indicators, not reliable judgments of intent or communication quality.",
            "Speaker shares measure transcript words and turns, not influence, effort, or meeting contribution quality.",
            "Timing gaps may reflect editing, diarization, or transcript-export behavior rather than silence.",
            "The tool does not infer emotion, personality, competence, or psychological safety.",
        ],
    }
