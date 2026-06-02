# -*- coding: utf-8 -*-
import openai
import os
from pathlib import Path
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent
DEFAULT_DATE = "20250715"

load_dotenv(PROJECT_ROOT / ".env")

client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# 通用调用 GPT 接口
def generate_completion(prompt: str, model="gpt-4o") -> str:
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": "你是一个中文播客脚本写手，擅长总结足球新闻和撰写自然口语化对话。"},
            {"role": "user", "content": prompt}
        ],
        temperature=0.7,
        max_tokens=600
    )
    return response.choices[0].message.content.strip()

# 从 Pod{i}.txt 生成每条新闻的摘要（20~30字）
def generate_summaries(pod_dir: Path, start_idx=1) -> list[str]:
    summaries = []
    i = start_idx
    while True:
        pod_path = pod_dir / f"Pod{i}.txt"
        if not pod_path.exists():
            break
        news_text = pod_path.read_text(encoding="utf-8").strip()
        if not news_text:
            print(f"⚠️ 跳过空文件：{pod_path.name}")
            i += 1
            continue
        prompt = f"请将以下播客内容概括为一句话，不超过三十字，保留新闻关键信息，用中文表达：\n{news_text}"
        summary = generate_completion(prompt)
        summaries.append(f"- {summary}")
        print(f"✅ 已生成摘要：{summary}")
        i += 1
    summary_file = pod_dir / "news_summaries.txt"
    summary_file.write_text("\n".join(summaries), encoding="utf-8")
    print(f"📝 摘要已保存至：{summary_file}")
    return summaries

# 加载开场 prompt 模板，插入 {{news_summaries}}
def load_intro_prompt(template_path: str, summaries: list[str]) -> str:
    with open(template_path, "r", encoding="utf-8") as f:
        template = f.read()
    summaries_text = "\n".join(summaries)
    return template.replace("{{news_summaries}}", summaries_text.strip())

# ✅ 主函数：生成 summaries 和 Pod0
def main(date: str = DEFAULT_DATE):
    pod_dir = PROJECT_ROOT / "examples" / "output_podcasts" / date
    prompt_path = PROJECT_ROOT / "prompts" / "intro_prompt.txt"
    output_path = pod_dir / "Pod0.txt"

    summaries = generate_summaries(pod_dir, start_idx=1)
    prompt_text = load_intro_prompt(prompt_path, summaries)
    pod0_text = generate_completion(prompt_text)
    output_path.write_text(pod0_text, encoding="utf-8")
    print(f"🎙️ Pod0 已生成：{output_path}")

if __name__ == "__main__":
    main()
