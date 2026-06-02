from pathlib import Path
from pydub import AudioSegment

PROJECT_ROOT = Path(__file__).resolve().parent
DEFAULT_DATE = "20250715"
ASSETS_DIR = PROJECT_ROOT / "assets"

# ====== 配置路径 ======
SEGMENTS_DIR = PROJECT_ROOT / "examples" / "output_segments" / DEFAULT_DATE
OUTPUT_PATH = PROJECT_ROOT / "examples" / "final_output" / DEFAULT_DATE
OUTPUT_PATH.mkdir(parents=True, exist_ok=True)

# 音效路径（加入淡入淡出处理）
intro_music = AudioSegment.from_wav(ASSETS_DIR / "intro_music.wav").fade_in(1000).apply_gain(-18)
transition_music = AudioSegment.from_wav(ASSETS_DIR / "transition_music.wav").fade_in(500)
ending_music = AudioSegment.from_wav(ASSETS_DIR / "ending_music.wav").fade_out(2000)
background_music = AudioSegment.from_wav(ASSETS_DIR / "background_music.wav").apply_gain(-18)

# 拼接播客主函数
def assemble_podcast_from_segments():
    full_episode = intro_music

    is_first = True  # 控制首段是否添加转场音乐

    pod_dirs = sorted(SEGMENTS_DIR.glob("Pod*"), key=lambda p: int(p.stem.lower().replace("pod", "")))

    for pod_dir in pod_dirs:
        print(f"[🎧] 处理段落：{pod_dir.name}")

        pod_audio = AudioSegment.silent(duration=500)

        wav_files = sorted(pod_dir.glob("line_*.wav"))
        if not wav_files:
            print(f"[!] 段落 {pod_dir.name} 中没有找到音频文件")
            continue

        for wav_file in wav_files:
            audio = AudioSegment.from_wav(wav_file)
            pod_audio += audio + AudioSegment.silent(duration=200)

        is_last = pod_dir == pod_dirs[-1]

        # 所有段落都延长背景音乐，区别在于最后一段更长且 fade_out
        extra_bgm_duration = 8000 if is_last else 2000  # 毫秒
        fade_out_duration = 3000 if is_last else 2000

        bgm_length_needed = len(pod_audio) + extra_bgm_duration
        looped_bgm = background_music * ((bgm_length_needed // len(background_music)) + 1)
        bgm_with_fade = looped_bgm[:bgm_length_needed].fade_out(fade_out_duration)

        pod_with_bgm = bgm_with_fade.overlay(pod_audio)

        # 拼接当前段落到主音轨
        if is_first:
            full_episode += pod_with_bgm
            is_first = False
        else:
            full_episode += transition_music + pod_with_bgm

    final_path = OUTPUT_PATH / "episode_final.wav"
    full_episode.export(final_path, format="wav")
    print(f"[✓] 完整播客已生成：{final_path}")

if __name__ == "__main__":
    assemble_podcast_from_segments()
