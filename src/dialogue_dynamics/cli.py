import argparse
from pathlib import Path
from .analyzer import analyze, parse_srt
from .report import write_reports


def main() -> int:
    parser = argparse.ArgumentParser(description="Explore participation and interaction patterns in speaker-labelled SRT meeting transcripts.")
    parser.add_argument("transcript", type=Path, help="Path to a speaker-labelled .srt file")
    parser.add_argument("--out", type=Path, default=Path("results"), help="Output directory (default: results)")
    args = parser.parse_args()
    if not args.transcript.is_file():
        parser.error(f"Transcript not found: {args.transcript}")
    result = analyze(parse_srt(args.transcript))
    paths = write_reports(result, args.out, args.transcript.stem)
    print("Analysis complete:")
    for path in paths:
        print(f" - {path}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
