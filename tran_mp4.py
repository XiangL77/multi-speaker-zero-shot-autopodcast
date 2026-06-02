import subprocess
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
DEFAULT_DATE = "20250715"

# ====== 配置路径 ======
BASE_DIR = PROJECT_ROOT / "examples" / "final_output" / DEFAULT_DATE
BASE_DIR.mkdir(parents=True, exist_ok=True)
WAV_PATH = BASE_DIR / "episode_final.wav"
MP3_PATH = BASE_DIR / "episode_final.mp3"
COVER_PATH = PROJECT_ROOT / "assets" / "cover.jpg"
OUTPUT_VIDEO_PATH = BASE_DIR / "episode_final.mp4"

# ====== 工具函数：转换 WAV 为 MP3 ======
def convert_wav_to_mp3(wav_path: Path, mp3_path: Path):
    print(f"[🎵] 正在转换 WAV 为 MP3：{mp3_path.name}")
    subprocess.run([
        "ffmpeg", "-y",
        "-i", f"file:{wav_path.as_posix()}",
        "-b:a", "192k",
        str(mp3_path)
    ], check=True)
    print("[✓] 音频转换完成")

def create_video_from_image_and_audio(
    image_path: Path,
    audio_path: Path,
    output_path: Path,
    resolution: tuple = (1920, 1080)
):
    width, height = resolution
    print(f"[🎬] 正在合成视频（分辨率 {width}x{height}）：{output_path.name}")

    # 构造视频滤镜命令：缩放 + 居中填充
    scale_pad_filter = (
        f"scale={width}:{height}:force_original_aspect_ratio=decrease,"
        f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2"
    )

    subprocess.run([
        "ffmpeg", "-y",
        "-loop", "1",
        "-framerate", "25",
        "-i", f"file:{image_path.as_posix()}",
        "-i", f"file:{audio_path.as_posix()}",
        "-shortest",
        "-vf", scale_pad_filter,
        "-c:v", "libx264",
        "-preset", "ultrafast",
        "-c:a", "aac",
        "-b:a", "192k",
        "-pix_fmt", "yuv420p",
        str(output_path)
    ], check=True)

    print("[✅] 视频合成完成")

# ====== 主函数 ======
if __name__ == "__main__":
    convert_wav_to_mp3(WAV_PATH, MP3_PATH)
    create_video_from_image_and_audio(COVER_PATH, MP3_PATH, OUTPUT_VIDEO_PATH)

