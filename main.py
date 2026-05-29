"""
main.py - AI 电脑控制助手入口

用法：
  # 交互模式（推荐）
  python main.py

  # 命令行模式
  python main.py --task "打开记事本，输入 hello world"
  python main.py --task "打开浏览器搜索今天天气" --provider openai
  python main.py --task "帮我整理桌面文件" --provider ollama
"""

import argparse
import sys
from pathlib import Path

# 确保可以导入项目模块
sys.path.insert(0, str(Path(__file__).parent))

import config
from core.screen import ScreenCapture
from core.controller import Controller
from llm.factory import create_llm
from agents.agent import DesktopAgent


BANNER = """
╔══════════════════════════════════════╗
║   🤖 AI 电脑控制助手 v{ver:<19} ║
║   截图 → AI分析 → 执行操作 → 循环    ║
╚══════════════════════════════════════╝
""".strip()


def parse_args():
    parser = argparse.ArgumentParser(
        description="AI 电脑控制助手 - 让 AI 操控你的电脑",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python main.py                          # 交互模式
  python main.py --task "打开计算器"       # 命令行模式
  python main.py -t "搜索AI新闻" -p ollama # 使用本地Ollama
  python main.py -t "帮我整理桌面" -s       # 保存截图方便调试
        """,
    )
    parser.add_argument("--task", "-t", help="任务描述（不指定则进入交互模式）")
    parser.add_argument(
        "--provider", "-p", default=config.LLM_PROVIDER,
        choices=["openai", "anthropic", "ollama", "custom"],
        help="AI 供应商 (默认: %(default)s)",
    )
    parser.add_argument(
        "--model", "-m", default="",
        help="模型名称（覆盖默认配置）",
    )
    parser.add_argument(
        "--api-key", "-k", default="",
        help="API 密钥（覆盖环境变量）",
    )
    parser.add_argument(
        "--api-url", "-u", default="",
        help="API 地址（覆盖默认）",
    )
    parser.add_argument(
        "--max-steps", type=int, default=config.MAX_STEPS,
        help=f"最大执行步数 (默认: {config.MAX_STEPS})",
    )
    parser.add_argument(
        "--save-screenshots", "-s", action="store_true",
        default=config.SAVE_SCREENSHOTS,
        help="保存中间截图到 screenshots/ 目录",
    )
    return parser.parse_args()


def interactive_mode(agent_factory):
    """交互式 Shell"""
    print("输入任务描述，或输入 exit/quit 退出\n")

    while True:
        try:
            task = input("🎯 请输入任务 > ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n\n再见！")
            break

        if not task:
            continue
        if task.lower() in ("exit", "quit", "q"):
            print("再见！")
            break

        agent = agent_factory()
        agent.run(task)
        print()


def main():
    args = parse_args()

    print(BANNER.format(ver="0.1.0"))
    print(f"  模型: {args.provider} | 最大步数: {args.max_steps}\n")

    def create_agent() -> DesktopAgent:
        # 确定配置
        provider = args.provider
        api_key = args.api_key or config.OPENAI_API_KEY
        api_url = args.api_url or config.OPENAI_BASE_URL
        model = args.model

        if provider == "openai":
            model = model or config.OPENAI_MODEL
            api_url = api_url or config.OPENAI_BASE_URL
            if not api_key:
                print("⚠️  未设置 OPENAI_API_KEY")
                print("   请设置环境变量或在命令行传入 --api-key\n")
        elif provider == "anthropic":
            provider = "openai"  # 通过兼容层
            model = model or config.ANTHROPIC_MODEL
            api_key = api_key or config.ANTHROPIC_API_KEY
            api_url = "https://api.anthropic.com/v1"  # 假设兼容
        elif provider == "ollama":
            model = model or config.OLLAMA_MODEL
            api_url = api_url or config.OLLAMA_BASE_URL

        llm = create_llm(
            provider=provider,
            api_key=api_key,
            model=model,
            base_url=api_url,
        )

        return DesktopAgent(
            llm=llm,
            screen=ScreenCapture(scale=config.SCREENSHOT_SCALE),
            controller=Controller(confirm_danger=config.CONFIRM_DANGER),
            max_steps=args.max_steps,
            step_delay=config.STEP_DELAY,
            save_screenshots=args.save_screenshots,
            screenshot_dir=Path(config.SCREENSHOT_DIR),
        )

    if args.task:
        # 命令行模式
        agent = create_agent()
        agent.run(args.task)
    else:
        # 交互模式
        print("=" * 46)
        print("  交互模式 - 直接输入任务开始使用")
        print("  安全提示: 鼠标移到左上角可紧急停止")
        print("=" * 46 + "\n")
        interactive_mode(create_agent)


if __name__ == "__main__":
    main()
