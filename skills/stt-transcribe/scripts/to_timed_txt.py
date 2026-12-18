"""mlx-whisper JSON 결과를 `[mm:ss]문장` 줄 형식으로 바꾼다.

사용: python3 -I to_timed_txt.py <결과.json> > <결과_timed.txt>
한 시간이 넘으면 `[h:mm:ss]` 로 쓴다.
"""
import json
import sys


def stamp(seconds: float) -> str:
    total = int(seconds)
    hours, rest = divmod(total, 3600)
    minutes, secs = divmod(rest, 60)
    if hours:
        return f"{hours}:{minutes:02d}:{secs:02d}"
    return f"{minutes:02d}:{secs:02d}"


def main() -> None:
    with open(sys.argv[1], encoding="utf-8") as f:
        result = json.load(f)
    for segment in result.get("segments", []):
        text = segment.get("text", "").strip()
        if text:
            print(f"[{stamp(segment['start'])}]{text}")


if __name__ == "__main__":
    main()
