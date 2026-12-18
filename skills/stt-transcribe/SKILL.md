---
name: stt-transcribe
description: 음성, 녹음 파일(m4a, mp3, wav, mp4 등)을 이 맥에서 mlx-whisper(large-v3-turbo)로 받아쓰기(STT)한다. 사용자가 녹음 파일을 첨부하며 "전사해줘", "받아써줘", "STT", "녹음 텍스트로", "whisper 돌려" 같이 요청하면 쓴다. 따로 설치된 whisper 명령은 없고 uvx로 그때그때 띄운다.
---

# stt-transcribe

녹음 파일을 이 맥(Apple Silicon)에서 mlx-whisper로 전사한다. 외부 서비스로 음성을 보내지 않는다.

## 설치 상태 (2026-12-18 확인)

- `whisper`, `mlx_whisper` 같은 명령은 PATH 에 없다. `uvx --from mlx-whisper mlx_whisper` 로 띄우면 uv 캐시(`~/.cache/uv`)의 패키지를 쓴다. 캐시가 지워졌으면 첫 실행에 내려받는다.
- 모델 `mlx-community/whisper-large-v3-turbo` 는 Hugging Face 캐시(`~/.cache/huggingface/hub/`, 약 3GB)에 있다.
- `ffmpeg` 는 Homebrew(`/opt/homebrew/bin/ffmpeg`)에 있다. 길이 확인은 `ffprobe` 로 한다.

## 절차

1. 길이를 본다. 2026-12-18에 98분 녹음이 약 6분 걸렸다(패키지 설치 포함). 길면 백그라운드로 돌린다.

   ```bash
   ffprobe -v error -show_entries format=duration -of csv=p=0 "<음성 파일>"
   ```

2. 작업 폴더(세션 scratchpad 의 `stt/`)에서 전사한다. 원본 파일은 옮기거나 고치지 않는다.

   ```bash
   uvx --from mlx-whisper mlx_whisper "<음성 파일>" \
     --model mlx-community/whisper-large-v3-turbo \
     --language ko \
     --output-format all --output-dir . --output-name <이름> \
     --condition-on-previous-text False > run.log 2>&1; echo "exit $?" >> run.log
   ```

   - `--language ko`: 언어 자동 판별이 앞부분 침묵에서 틀리는 일을 막는다. 다른 언어면 바꾼다.
   - `--condition-on-previous-text False`: 앞 문장을 이어받아 같은 말을 되풀이하는 일을 줄인다.
   - 결과로 `<이름>.txt/.srt/.vtt/.tsv/.json` 이 나온다.
   - 같은 시간에 `uvx --from mlx-whisper` 를 두 번 띄우지 않는다. 두 번째가 캐시 잠금에 걸려 멈춘다(2026-12-18 `--help` 가 2분 넘게 멈춤).

3. 시각이 붙은 원문을 만든다. 사람이 읽고 다른 전사와 맞대기 쉽도록 `[mm:ss]문장` 줄로 바꾼다.

   ```bash
   python3 -I ~/.claude/skills/stt-transcribe/scripts/to_timed_txt.py <이름>.json > <이름>_timed.txt
   ```

4. 결과를 훑어 아래 "알려진 오류"를 확인하고, 원문 파일을 사용자가 정한 곳(없으면 묻는다)에 둔다. 사용자에게는 길이, 걸린 시간, 저장 경로, 눈에 띈 오류를 알린다.

## 알려진 오류 (Whisper 원문을 그대로 믿지 않는다)

- 침묵, 잡음 구간에서 없는 말을 지어낸다. 2026-12-15 면접 녹음에서 `[00:30]다음 영상에서 만나요.` 가 나왔다. "시청해 주셔서 감사합니다", "구독과 좋아요" 류도 같은 오류다. 녹음 처음과 끝, 긴 침묵 앞뒤를 특히 본다.
- 같은 말을 수십 번 되풀이하며 그 뒤 문장까지 잃는다. 2026-12-18 면접 녹음(98분)에서 `네` 30번, `아` 수백 번, `Q. 서버클트는?` 16번 같은 줄이 생겼고, 그런 구간 7곳(각 약 30초)의 실제 대화가 통째로 빠졌다. 같은 줄이 이어지면 그 구간은 다른 전사로 메운다.
- 화자를 나누지 않는다. 화자 구분이 필요하면 다글로 같은 다른 전사와 맞대어 쓴다.
- 고유명사와 영어 약어는 Whisper가 더 잘 잡는 편이지만(FDE, 온보딩), 틀리는 곳도 있다(널리지 베이스 → 멀리지 베이스). 다른 전사가 있으면 낱말마다 고른다.

## 프로젝트별 관례

- job 프로젝트(`~/Documents/ChatGPT/job`): 원문은 그 녹음을 다루는 문서와 같은 폴더에 `<날짜>_<주제>_STT원문_whisper.txt` 로 둔다. 다듬은 전사본은 `<날짜>_<주제>_전사.md` 로 따로 쓰고, 머리에 원문 파일과 모델, 언어 지정, 실행 날짜를 적는다(예: `docs/interview/2026-12-15_에고이즘_실무인터뷰_전사.md`).
