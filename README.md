# Auto Podcast Generator / 自动播客生成项目

## English

Auto Podcast Generator is a lightweight podcast automation workflow built on top of [index-tts/index-tts](https://github.com/index-tts/index-tts). It converts news text into Chinese podcast scripts, generates an intro segment, synthesizes line-level speech with IndexTTS, supports optional line-by-line tuning, and exports final audio/video files for publishing.

Please install and configure [index-tts/index-tts](https://github.com/index-tts/index-tts) before running the TTS generation step. This repository only contains the podcast automation layer, prompts, sample assets, examples, and tuning notebook. It does not include IndexTTS model checkpoints or API keys.

Demo video: [Bilibili showcase](https://www.bilibili.com/video/BV1QauEz1ECc/?spm_id_from=333.1387.homepage.video_card.click&vd_source=6b02ebeffe71f7205a7cae882b385489)

## Execution Order

```text
1. gen_multi_news.py
2. gen_intro.py
3. gen_tts_segments.py
4. notebooks/line_by_line_tuning_test.ipynb
5. gen_episode.py
6. tran_mp4.py
```

## Episode Playback Order

```text
Pod0 intro
  -> Pod1 first news
  -> Pod2 middle news
  -> ...
  -> PodN final news / outro
```

## Code Modules

### `gen_multi_news.py`

Generates podcast dialogue scripts from multiple news text files.

Input:

- `examples/news_folder/<date>/news1.txt`
- `examples/news_folder/<date>/news2.txt`
- Additional `news*.txt` files

Output:

- `examples/output_podcasts/<date>/Pod1.txt`
- `examples/output_podcasts/<date>/Pod2.txt`
- Additional generated podcast script segments

The script selects `first_prompt.txt`, `middle_prompt.txt`, or `outro_prompt.txt` according to the news position, then calls the OpenAI API to rewrite each news item into natural Chinese podcast dialogue.

### `gen_intro.py`

Generates the opening segment of the episode.

Input:

- Generated scripts such as `examples/output_podcasts/<date>/Pod1.txt`
- `prompts/intro_prompt.txt`

Output:

- `examples/output_podcasts/<date>/news_summaries.txt`
- `examples/output_podcasts/<date>/Pod0.txt`

Although the intro appears first in the final episode, this script runs after `gen_multi_news.py`, because it summarizes the already generated `Pod1`, `Pod2`, and later segments before writing `Pod0`.

### `gen_tts_segments.py`

Synthesizes every dialogue line into a separate audio file with IndexTTS.

Input:

- `examples/output_podcasts/<date>/Pod0.txt`
- `examples/output_podcasts/<date>/Pod1.txt`
- Additional `Pod*.txt` files
- Host reference audio from `assets/hostA.wav` and `assets/hostB.wav`
- Local IndexTTS model checkpoints

Output:

- `examples/output_segments/<date>/Pod0/line_01_主持人A.wav`
- `examples/output_segments/<date>/Pod0/line_02_主持人B.wav`
- Additional line-level `.wav` files

The script parses speaker-formatted lines, chooses the corresponding host voice, runs IndexTTS, adjusts speed and volume, and saves each line as a standalone audio segment.

### `notebooks/line_by_line_tuning_test.ipynb`

Optional line-by-line tuning notebook.

Use this notebook after the first TTS pass. It allows you to listen to individual lines, adjust parameters, regenerate specific lines, and avoid rebuilding the whole episode.

The main helper function is:

```python
regenerate_line(
    pod_name: str,
    line_number: int,
    overwrite=True,
    speed=None,
    volume_db=None,
    temperature=None,
)
```

Parameters:

- `pod_name`: Podcast script name, for example `"Pod0"`.
- `line_number`: Line number to regenerate, starting from `1`.
- `overwrite`: If `False` and the target audio already exists, skip regeneration.
- `speed`: Optional speech speed override. If `None`, the value from `PROMPT_CONFIG` is used.
- `volume_db`: Optional volume gain override in dB. If `None`, the value from `PROMPT_CONFIG` is used.
- `temperature`: Optional IndexTTS generation temperature. If `None`, the default value `1.2` is used.

Example:

```python
regenerate_line("Pod0", 3, speed=1.15, volume_db=1, temperature=1.0)
```

### `gen_episode.py`

Assembles the full podcast episode from line-level audio segments.

Input:

- `examples/output_segments/<date>/Pod*/line_*.wav`
- `assets/intro_music.wav`
- `assets/transition_music.wav`
- `assets/ending_music.wav`
- `assets/background_music.wav`

Output:

- `examples/final_output/<date>/episode_final.wav`

The script loads all `Pod*` segment folders in order, concatenates dialogue lines, adds pauses, transition music, and background music, then exports the final `.wav` episode.

### `tran_mp4.py`

Creates publishing-ready MP3 and MP4 files from the final episode.

Input:

- `examples/final_output/<date>/episode_final.wav`
- `assets/cover.jpg`

Output:

- `examples/final_output/<date>/episode_final.mp3`
- `examples/final_output/<date>/episode_final.mp4`

The script converts the final WAV to MP3, then combines the MP3 with the cover image to create a static-cover MP4 video.

## Acknowledgements

This project is built on top of [index-tts/index-tts](https://github.com/index-tts/index-tts). Thanks to the IndexTTS authors and contributors for providing the speech synthesis framework used by this workflow.

## 中文

Auto Podcast Generator 是一个基于 [index-tts/index-tts](https://github.com/index-tts/index-tts) 搭建的轻量级自动播客生成项目。它可以把新闻文本转换成中文播客脚本，生成开场白，使用 IndexTTS 逐句合成语音，支持逐句微调，并导出用于发布的音频和视频文件。

运行语音合成步骤前，请先安装并配置 [index-tts/index-tts](https://github.com/index-tts/index-tts) 1.5版本。本仓库只包含播客自动生成相关脚本、prompt、示例素材、示例文件和逐句微调 notebook，不包含 IndexTTS 模型权重或 API key。

展示视频：[Bilibili showcase](https://www.bilibili.com/video/BV1QauEz1ECc/?spm_id_from=333.1387.homepage.video_card.click&vd_source=6b02ebeffe71f7205a7cae882b385489)

## 代码运行顺序

```text
1. gen_multi_news.py
2. gen_intro.py
3. gen_tts_segments.py
4. notebooks/line_by_line_tuning_test.ipynb
5. gen_episode.py
6. tran_mp4.py
```

## 播客播放顺序

```text
Pod0 开场
  -> Pod1 第一条新闻
  -> Pod2 中间新闻
  -> ...
  -> PodN 最后一条新闻 / 收尾
```

## 代码模块说明

### `gen_multi_news.py`

作用：把多条新闻文本生成播客对话脚本。

输入：

- `examples/news_folder/<date>/news1.txt`
- `examples/news_folder/<date>/news2.txt`
- 其他 `news*.txt` 文件

输出：

- `examples/output_podcasts/<date>/Pod1.txt`
- `examples/output_podcasts/<date>/Pod2.txt`
- 其他生成后的播客脚本片段

这段代码会根据新闻在整期节目中的位置选择 `first_prompt.txt`、`middle_prompt.txt` 或 `outro_prompt.txt`，然后调用 OpenAI API，把每条新闻改写成自然口语化的中文播客对话。

### `gen_intro.py`

作用：生成整期播客的开场部分。

输入：

- 已生成的播客脚本，例如 `examples/output_podcasts/<date>/Pod1.txt`
- `prompts/intro_prompt.txt`

输出：

- `examples/output_podcasts/<date>/news_summaries.txt`
- `examples/output_podcasts/<date>/Pod0.txt`

虽然 `Pod0` 在最终节目中最先播放，但这段代码需要在 `gen_multi_news.py` 之后运行，因为它会先总结已经生成的 `Pod1`、`Pod2` 等内容，再生成开场白。

### `gen_tts_segments.py`

作用：用 IndexTTS 把播客脚本逐句合成为音频。

输入：

- `examples/output_podcasts/<date>/Pod0.txt`
- `examples/output_podcasts/<date>/Pod1.txt`
- 其他 `Pod*.txt` 文件
- `assets/hostA.wav` 和 `assets/hostB.wav` 中的主持人参考音频
- 本地 IndexTTS 模型权重

输出：

- `examples/output_segments/<date>/Pod0/line_01_主持人A.wav`
- `examples/output_segments/<date>/Pod0/line_02_主持人B.wav`
- 其他逐句 `.wav` 音频文件

这段代码会解析脚本里的主持人对话行，根据主持人名称选择对应的声音配置，调用 IndexTTS 合成语音，并对每一句做语速和音量处理，最后保存成独立音频片段。

### `notebooks/line_by_line_tuning_test.ipynb`

作用：可选的逐句微调 notebook。

这个 notebook 应该在第一次 TTS 分句生成之后使用。它可以逐句试听、调整参数、重新生成指定句子，从而避免每次都重新生成整期节目。

核心辅助函数是：

```python
regenerate_line(
    pod_name: str,
    line_number: int,
    overwrite=True,
    speed=None,
    volume_db=None,
    temperature=None,
)
```

参数说明：

- `pod_name`：播客文件名，例如 `"Pod0"`。
- `line_number`：要重新生成的行号，从 `1` 开始。
- `overwrite`：如果为 `False` 且目标音频已经存在，则跳过重新生成。
- `speed`：可选，重设语速；如果为 `None`，则读取 `PROMPT_CONFIG` 中的默认值。
- `volume_db`：可选，重设音量增益，单位为 dB；如果为 `None`，则读取 `PROMPT_CONFIG` 中的默认值。
- `temperature`：可选，重设 IndexTTS 生成温度；如果为 `None`，默认使用 `1.2`。

示例：

```python
regenerate_line("Pod0", 3, speed=1.15, volume_db=1, temperature=1.0)
```

### `gen_episode.py`

作用：把所有分句音频拼接成完整播客节目。

输入：

- `examples/output_segments/<date>/Pod*/line_*.wav`
- `assets/intro_music.wav`
- `assets/transition_music.wav`
- `assets/ending_music.wav`
- `assets/background_music.wav`

输出：

- `examples/final_output/<date>/episode_final.wav`

这段代码会按 `Pod*` 顺序读取所有分句音频，加入停顿、转场音乐和背景音乐，最后导出完整的 `.wav` 播客节目。

### `tran_mp4.py`

作用：把最终节目转换成发布用的 MP3 和 MP4。

输入：

- `examples/final_output/<date>/episode_final.wav`
- `assets/cover.jpg`

输出：

- `examples/final_output/<date>/episode_final.mp3`
- `examples/final_output/<date>/episode_final.mp4`

这段代码会先把最终 WAV 转成 MP3，然后把 MP3 和封面图合成为一个静态封面视频 MP4。

## 鸣谢

本项目基于 [index-tts/index-tts](https://github.com/index-tts/index-tts) 搭建。感谢 IndexTTS 作者和贡献者提供语音合成框架，使这个自动播客生成流程能够实现。
