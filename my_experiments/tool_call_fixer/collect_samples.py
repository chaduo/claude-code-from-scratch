"""收集 Tool Call 样本（好的和坏的）"""
import sys
import os
# 1. 强行注入局域网 Ollama 的地址
os.environ.setdefault("OPENAI_BASE_URL", "http://127.0.0.1:11434/v1")

# 2. 注入 Ollama 默认的 API Key（随便填不为空即可，这里用 ollama）
os.environ["OPENAI_API_KEY"] = "ollama"

# （可选）如果原项目支持通过环境变量读取模型名，最好也加上
os.environ["OPENAI_MODEL_NAME"] = "qwen2.5-coder:7b"
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../..'))

import asyncio
import json
from agent.agent import Agent

# 30 条会触发 Tool Call 的 prompt
TEST_PROMPTS = [
    # --- 1. 基础文件与环境操作 (read_file, list_files) ---
    "读取当前目录下的 package.json 文件内容",
    "列出 src 目录下所有的 .ts 文件 (匹配 **/*.ts)",
    "查看 ./config/settings.yaml 的内容",
    "查找当前目录下所有匹配 *.py 的文件",

    # --- 2. 系统命令与网络请求 (run_shell, web_fetch) ---
    "执行命令 ls -la 并告诉我结果",
    "运行 pytest -v 跑一下所有的单元测试",
    "用 pip install -r requirements.txt 安装依赖",
    "抓取 https://news.ycombinator.com 的网页文本内容",

    # --- 3. 检索与定位 (grep_search, search_code) ---
    "用 grep_search 搜索 src 目录下所有包含 'TODO' 的行，仅包含 *.ts",
    "语义搜索 (search_code) 代码库中处理 '用户登录验证' 的逻辑在哪里",
    "全局搜索报错信息 'ConnectionRefusedError: [Errno 111]'",
    "查找哪些文件定义了 'Agent' 类",

    # --- 4. 高级调度与规划 (agent, skill, tool_search, plan_mode) ---
    "启动一个 type 为 'explore' 的子智能体 (agent)，帮我探索一下当前项目结构",
    "调用名为 'code_review' 的 skill 对代码进行审查",
    "用 tool_search 搜索一下有没有处理图片或数据库的 deferred 工具",
    "进入规划模式 (enter_plan_mode)",

    # =====================================================================
    # ⚠️ 进阶高危测试：专为触发 JSON 解析崩溃设计，用于检验你的修复器 (Fixer)
    # =====================================================================

    # 5. 代码与多行文本写入 (write_file) - 容易触发换行符未转义或 Markdown 嵌套错误
    "新建 utils.py，写一个带有完整注释和类型提示的快速排序函数",
    "创建一个 config.json，内容为包含嵌套字典的 JSON：{\"db\": {\"host\": \"localhost\", \"port\": 3306}}",
    "创建一个 README.md，里面包含一个 Python 的代码块（使用反引号包裹）",
    "写入一个包含特殊转义路径的文件，例如：C:\\Windows\\System32\\drivers",

    # 6. 精准替换 (edit_file) - 容易触发引号混杂或缩进丢失
    "修改 main.py，把精确匹配的 `PORT = 8080` 替换为 `PORT = 3000`",
    "编辑 app.ts，把 `console.log('started');` 替换为 `logger.info(\"Server started\");`",
    "修改 regex.py，把 `re.compile('[A-Z]+')` 替换为邮箱正则 `re.compile(r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$')`",
    "在 config.py 中，将 old_string 为 `debug_mode = True` 的行修改为 `debug_mode = False`",

    # 7. 复杂 Shell 参数 (run_shell) - 容易触发内层引号未转义
    "用 run_shell 执行一行带引号的 Python 代码：python -c \"import json; print(json.dumps({'test': 1}))\"",
    "执行 shell 命令，用 awk 提取 nginx 日志的第一列：awk '{print $1}' access.log",
    
    # 8. 复合与边界参数
    "启动一个通用的子智能体 (agent)，description 是 'fix bug'，prompt 中包含一段极长的多行对白",
    "抓取一个带复杂参数的 URL：http://example.com/api?user=1&token=abc&v=2",
    "调用名为 'git_commit' 的 skill，传入的 args 参数是一段 JSON 字符串 `{\"msg\": \"fix: typo in readme\"}`",
    "搜索正则表达式 `function\\s+[a-zA-Z_]+\\s*\\(` 来查找所有的 JavaScript 函数定义"
]

async def collect_samples():
    agent = Agent(
        api_base=os.environ.get("OPENAI_BASE_URL", "http://127.0.0.1:11434/v1"),
        api_key="ollama",
        model="qwen2.5-coder:7b",
        # use_openai=True,  # 必须设置为 True 才能用 Ollama
    )

    samples = []
    for i, prompt in enumerate(TEST_PROMPTS):
        print(f"\n[{i+1}/{len(TEST_PROMPTS)}] Testing: {prompt}")

        try:
            # 使用 run_once 获取模型原始输出
            result = await agent.run_once(prompt)

            # 记录样本
            sample = {
                "id": i + 1,
                "prompt": prompt,
                "raw_output": result["text"],
                "tokens": result["tokens"],
                "parsed": None,  # 你需要人工标注
                "is_valid": None,  # 你需要人工标注
            }
            samples.append(sample)

            # 保存到文件
            with open("samples_raw.jsonl", "a", encoding="utf-8") as f:
                f.write(json.dumps(sample, ensure_ascii=False) + "\n")

        except Exception as e:
            print(f"❌ Error on prompt {i+1}: {e}")
            continue

    print(f"\n✅ 收集完成！共 {len(samples)} 条样本")
    print("请人工标注 samples_raw.jsonl 中的 parsed 和 is_valid 字段")

if __name__ == "__main__":
    asyncio.run(collect_samples())
