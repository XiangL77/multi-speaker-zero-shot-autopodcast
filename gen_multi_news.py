# -*- coding: utf-8 -*-
import openai
import os
from pathlib import Path
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent
DEFAULT_DATE = "20250715"

load_dotenv(PROJECT_ROOT / ".env")

client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# 📄 加载 Prompt 模板
def load_prompt(template_path: str, news_text: str) -> str:
    with open(template_path, "r", encoding="utf-8") as f:
        template = f.read()
    return template.replace("{{news}}", news_text.strip())

# 🧠 调用 GPT 模型生成文本
def generate_script(prompt: str, model="gpt-4o") -> str:
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": "你是一个中文播客脚本写手，擅长把足球新闻改写为对话形式的播讲内容。"},
            {"role": "user", "content": prompt}
        ],
        temperature=0.9,
        max_tokens=600
    )
    return response.choices[0].message.content.strip()

# 📥 从文件夹读取 news{i}.txt
def load_news_list_from_folder(folder_path: Path) -> list[str]:
    news_files = sorted(folder_path.glob("news*.txt"), key=lambda p: int(p.stem.replace("news", "")))
    return [p.read_text(encoding="utf-8").strip() for p in news_files]

# 🚀 主函数
def main(date: str = DEFAULT_DATE):
    news_dir = PROJECT_ROOT / "examples" / "news_folder" / date
    output_dir = PROJECT_ROOT / "examples" / "output_podcasts" / date
    output_dir.mkdir(parents=True, exist_ok=True)

    prompt_dir = PROJECT_ROOT / "prompts"
    first_prompt_path = prompt_dir / "first_prompt.txt"
    middle_prompt_path = prompt_dir / "middle_prompt.txt"
    outro_prompt_path = prompt_dir / "outro_prompt.txt"

    news_list = load_news_list_from_folder(news_dir)
    total_news = len(news_list)

    for i, news_text in enumerate(news_list):
        # ✅ 选择对应 prompt 文件
        if i == 0:
            prompt_path = first_prompt_path
        elif i == total_news - 1:
            prompt_path = outro_prompt_path
        else:
            prompt_path = middle_prompt_path

        # ✅ 生成脚本
        prompt = load_prompt(str(prompt_path), news_text)
        script = generate_script(prompt)
        output_path = output_dir / f"Pod{i+1}.txt"
        output_path.write_text(script, encoding="utf-8")
        print(f"✅ 已生成：{output_path}")

if __name__ == "__main__":
    main()
