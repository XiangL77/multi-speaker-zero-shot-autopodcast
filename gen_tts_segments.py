import os
import re
import tempfile
from pathlib import Path
from pydub import AudioSegment
from indextts.infer import IndexTTS
import librosa
import soundfile as sf
from IPython.display import Audio
import subprocess

# ========= 配置路径 =========
PROJECT_ROOT = Path(__file__).resolve().parent
DEFAULT_DATE = "20250715"
INDEXTTS_ROOT = Path(os.getenv("INDEXTTS_ROOT", r"F:\TTS\index-tts")) #使用你的indextts目录
CHECKPOINT_DIR = INDEXTTS_ROOT / "indextts" / "checkpoints"
CONFIG_PATH = CHECKPOINT_DIR / "config.yaml"

INPUT_DIR = PROJECT_ROOT / "examples" / "output_podcasts" / DEFAULT_DATE  # txt 脚本位置
OUTPUT_DIR = PROJECT_ROOT / "examples" / "output_segments" / DEFAULT_DATE  # 每句语音输出目录
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

LINE_PATTERN = re.compile(r"^\*\*(.*?)\*\*[:：](.+)$")
tts = IndexTTS(
    model_dir=str(CHECKPOINT_DIR),
    cfg_path=str(CONFIG_PATH)
)


PROMPT_CONFIG = {
    "主持人A": {
        "prompt_path": str(PROJECT_ROOT / "assets" / "hostA.wav"),
        "speed": 1.2,
        "volume_db": 0
    },
    "主持人B": {
        "prompt_path": str(PROJECT_ROOT / "assets" / "hostB.wav"),
        "speed": 1.3,
        "volume_db": 3
    }
}

def change_speed(audio: AudioSegment, speed: float) -> AudioSegment:
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as in_file:
        audio.export(in_file.name, format="wav")
        in_path = in_file.name

    out_file = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
    out_path = out_file.name
    out_file.close()

    # atempo 仅支持 0.5~2.0，所以做乘法分段
    if 0.5 <= speed <= 2.0:
        command = [
            "ffmpeg", "-y", "-i", in_path,
            "-filter:a", f"atempo={speed}",
            out_path
        ]
    else:
        raise ValueError("speed must be between 0.5 and 2.0 for atempo filter")

    subprocess.run(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    stretched = AudioSegment.from_wav(out_path)

    return stretched



def generate_tts_segments_from_txts(overwrite=False):
    for txt_file in sorted(INPUT_DIR.glob("Pod*.txt"), key=lambda p: int(p.stem.replace("Pod", ""))):
        pod_name = txt_file.stem  # e.g., "pod0"
        pod_dir = OUTPUT_DIR / pod_name
        pod_dir.mkdir(parents=True, exist_ok=True)

        with open(txt_file, encoding="utf-8") as f:
            lines = [line.strip() for line in f if line.strip()]

        line_id = 1
        for line in lines:
            match = LINE_PATTERN.match(line)
            if not match:
                print(f"[!] Skip malformed line: {line}")
                continue

            speaker, text = match.groups()
            speaker = speaker.strip()
            text = text.strip()

            if speaker not in PROMPT_CONFIG:
                print(f"[!] Unknown speaker '{speaker}' in {txt_file.name}")
                continue

            config = PROMPT_CONFIG[speaker]
            prompt_path = config["prompt_path"]
            speed = config["speed"]
            volume_db = config["volume_db"]

            # 输出路径：pod0/line_01_主持人A.wav
            filename = f"line_{line_id:02d}_{speaker}.wav"
            output_path = pod_dir / filename

            if output_path.exists() and not overwrite:
                print(f"[✓] Exists: {output_path}, skip")
                line_id += 1
                continue

            try:
                tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".wav")
                tmp_path = tmp.name
                tmp.close()

                tts.infer(prompt_path, text, tmp_path, temperature=1.2)
                audio = AudioSegment.from_wav(tmp_path)
                audio = change_speed(audio, speed).apply_gain(volume_db)
                audio.export(output_path, format="wav")
                print(f"[+]{pod_name}: Saved {output_path.name}")

            except Exception as e:
                print(f"[Error] {pod_name} line {line_id}: {e}")

            line_id += 1


from IPython.display import Audio


def regenerate_line(
        pod_name: str,
        line_number: int,
        overwrite=True,
        speed=None,
        volume_db=None,
        temperature=None
):
    """
    重新生成指定 pod 文件中的第几行语音并在 Jupyter 中播放。

    参数：
    - pod_name: 播客文件名（如 "pod0"）
    - line_number: 第几行（从 1 开始）
    - overwrite: 如果为 False 且已有音频文件，则跳过
    - speed: 可选，重设语速（默认读取 PROMPT_CONFIG）
    - volume_db: 可选，重设音量（默认读取 PROMPT_CONFIG）
    """
    txt_path = INPUT_DIR / f"{pod_name}.txt"
    if not txt_path.exists():
        print(f"[X] 文本文件不存在: {txt_path}")
        return

    with open(txt_path, encoding="utf-8") as f:
        lines = [line.strip() for line in f if line.strip()]

    if line_number < 1 or line_number > len(lines):
        print(f"[X] 行号超出范围：文件仅有 {len(lines)} 行")
        return

    line = lines[line_number - 1]
    match = LINE_PATTERN.match(line)
    if not match:
        print(f"[!] 第 {line_number} 行格式非法，跳过：{line}")
        return

    speaker, text = match.groups()
    speaker = speaker.strip()
    text = text.strip()

    if speaker not in PROMPT_CONFIG:
        print(f"[!] 未知的主持人：{speaker}")
        return

    config = PROMPT_CONFIG[speaker]
    prompt_path = config["prompt_path"]
    speed = speed if speed is not None else config["speed"]
    volume_db = volume_db if volume_db is not None else config["volume_db"]
    temperature = temperature if temperature is not None else 1.2

    pod_dir = OUTPUT_DIR / pod_name
    pod_dir.mkdir(parents=True, exist_ok=True)

    filename = f"line_{line_number:02d}_{speaker}.wav"
    output_path = pod_dir / filename

    if output_path.exists() and not overwrite:
        print(f"[✓] 已存在：{output_path}，未覆盖")
    else:
        print(f"[↻] 正在重新生成：{output_path.name}")
        try:
            tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".wav")
            tmp_path = tmp.name
            tmp.close()

            tts.infer(prompt_path, text, tmp_path, temperature=temperature)
            audio = AudioSegment.from_wav(tmp_path)
            audio = change_speed(audio, speed).apply_gain(volume_db)
            audio.export(output_path, format="wav")
            print(f"[✓] 生成完成：{output_path}")
        except Exception as e:
            print(f"[X] 合成失败：{e}")
            return

    return Audio(str(output_path))

if __name__ == "__main__":
    generate_tts_segments_from_txts()
