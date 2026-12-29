import csv
import html
import json
from pathlib import Path


def write_reports(result: dict, output_dir: str | Path, stem: str) -> list[Path]:
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    json_path = out / f"{stem}_analysis.json"
    csv_path = out / f"{stem}_speaker_participation.csv"
    html_path = out / f"{stem}_report.html"
    json_path.write_text(json.dumps(result, indent=2), encoding="utf-8")
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["speaker", "turns", "turn_share_pct", "words", "word_share_pct"])
        writer.writeheader()
        writer.writerows(result["participation"]["speakers"])
    overview = result["overview"]
    signals = result["interaction_signals"]
    rows = "".join(
        f"<tr><td>{html.escape(s['speaker'])}</td><td>{s['turns']}</td><td>{s['turn_share_pct']}%</td><td>{s['words']}</td><td>{s['word_share_pct']}%</td></tr>"
        for s in result["participation"]["speakers"]
    )
    limitations = "".join(f"<li>{html.escape(item)}</li>" for item in result["limitations"])
    html_path.write_text(f"""<!doctype html><html lang='en'><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>Dialogue dynamics report</title>
<style>body{{font:16px/1.55 system-ui,sans-serif;max-width:900px;margin:40px auto;padding:0 20px;color:#20242b}}h1{{line-height:1.15}}.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px}}.metric{{padding:16px;border:1px solid #ddd;border-radius:10px}}.value{{font-size:1.6rem;font-weight:700}}table{{border-collapse:collapse;width:100%;margin:16px 0}}td,th{{padding:9px;border-bottom:1px solid #ddd;text-align:left}}small{{color:#555}}</style>
<h1>Dialogue Dynamics Analysis</h1><p><small>Exploratory transcript analytics · heuristic signals only</small></p>
<div class='grid'><div class='metric'><div class='value'>{overview['turn_count']}</div>Turns</div><div class='metric'><div class='value'>{overview['speaker_count']}</div>Speakers</div><div class='metric'><div class='value'>{overview['word_count']}</div>Words</div><div class='metric'><div class='value'>{overview['words_per_minute']}</div>Words/min</div></div>
<h2>Participation by speaker</h2><table><thead><tr><th>Speaker</th><th>Turns</th><th>Turn share</th><th>Words</th><th>Word share</th></tr></thead><tbody>{rows}</tbody></table>
<h2>Interaction signals</h2><ul><li>Acknowledgement-pattern turns: {signals['acknowledgement_turns']} ({signals['acknowledgement_turn_share_pct']}%)</li><li>Encouragement-pattern turns: {signals['encouragement_turns']}</li><li>Specific-feedback-pattern turns: {signals['specific_feedback_turns']}</li><li>Question turns: {signals['question_turns']}</li><li>Action-oriented turns: {signals['action_oriented_turns']}</li><li>Mean gap between turns: {signals['mean_gap_between_turns_seconds']} seconds</li></ul>
<h2>Interpretation limits</h2><ul>{limitations}</ul></html>""", encoding="utf-8")
    return [json_path, csv_path, html_path]
