"""
run_demo.py - 多Agent协作Demo入口

支持两种模式:
  - REAL模式: 配置 OPENAI_API_KEY 后真实调用
  - SIM模式:  无API Key时自动模拟执行

用法:
  python run_demo.py          # 模拟模式（无API Key）
  python run_demo.py          # 真实模式（配置.env后自动切换）
"""

import os
import sys
import time
from pathlib import Path
from dotenv import load_dotenv

# 加载 .env 文件
env_path = Path(__file__).parent / ".env"
if env_path.exists():
    load_dotenv(env_path)
else:
    load_dotenv()

# 添加父目录到path，使demo_crew可导入
sys.path.insert(0, str(Path(__file__).parent))

from demo_crew import (
    get_llm_client,
    create_software_dev_crew,
    create_debate_crew,
    create_retro_crew,
)


def select_demo() -> int:
    """让用户选择要运行的Demo"""
    print()
    print("=" * 60)
    print("  多Agent协作 Demo 启动器")
    print("=" * 60)
    print()
    print("  请选择要运行的Demo:")
    print()
    print("  [1] 软件开发团队")
    print("      PM -> 架构师 -> 开发者 -> 审查者")
    print("      模拟一个功能从需求到代码的完整流程")
    print()
    print("  [2] 技术辩论队")
    print("      正方 -> 反方 -> 主持人")
    print("      针对技术选型进行正反方辩论")
    print()
    print("  [3] 项目复盘")
    print("      数据收集 -> 根因分析 -> 改进行动")
    print("      回顾项目问题并制定改进计划")
    print()
    print("  [q] 退出")
    print()

    while True:
        choice = input("  请输入 [1/2/3/q]: ").strip().lower()
        if choice in ("1", "2", "3", "q"):
            if choice == "q":
                print("\n  再见！\n")
                sys.exit(0)
            return int(choice)
        print("  无效选择，请重新输入。")


def get_user_input(scenario: int) -> str:
    """根据场景获取用户输入"""
    prompts = {
        1: (
            "请输入你想要开发的功能需求: \n"
            "  例如: 实现一个任务看板系统，支持拖拽排序、多用户协作、\n"
            "        通知提醒功能\n\n"
            "  > "
        ),
        2: (
            "请输入需要评估的技术选型问题: \n"
            "  例如: 我们的新项目应该用 FastAPI 还是 Django？\n\n"
            "  > "
        ),
        3: (
            "请描述项目情况和遇到的问题: \n"
            "  例如: 我们最近上线的用户系统在高峰期频繁超时，\n"
            "        测试环境没问题但生产环境有3秒延迟\n\n"
            "  > "
        ),
    }
    return input(prompts[scenario]).strip()


def run_software_dev_demo(llm_client, model: str, user_input: str):
    """运行软件开发团队Demo"""
    print()
    print("=" * 60)
    print("  Demo 1: 软件开发团队")
    print("  角色: 产品经理 -> 架构师 -> 开发者 -> 审查者")
    print("=" * 60)
    print()

    crew = create_software_dev_crew(llm_client, model)
    summary = crew.kickoff(initial_input=user_input)

    print()
    print("=" * 60)
    print("  最终输出汇总")
    print("=" * 60)
    print()

    roles = ["资深产品经理", "系统架构师", "高级开发工程师", "高级代码审查员"]
    for role in roles:
        output = crew.get_task_output(role)
        if output:
            print(f"\n{'-' * 50}")
            print(f"  [{role}]")
            print(f"{'-' * 50}")
            print()
            # 只显示前1500字符
            if len(output) > 1500:
                print(output[:1500])
                print(f"\n  ... (剩余 {len(output) - 1500} 字符已省略)")
            else:
                print(output)

    # 保存完整输出到文件
    output_dir = Path(__file__).parent / "outputs"
    output_dir.mkdir(exist_ok=True)
    output_file = output_dir / "software_dev_crew_output.md"

    all_output = f"# 多Agent协作输出 - 软件开发团队\n\n"
    all_output += f"## 用户需求\n\n{user_input}\n\n"
    all_output += f"---\n\n"

    for role in roles:
        output = crew.get_task_output(role)
        if output:
            all_output += f"## {role}\n\n{output}\n\n---\n\n"

    output_file.write_text(all_output, encoding="utf-8")
    print()
    print(f"  完整输出已保存到: {output_file}")


def run_debate_demo(llm_client, model: str, user_input: str):
    """运行辩论队Demo"""
    print()
    print("=" * 60)
    print("  Demo 2: 技术辩论队")
    print("  角色: 正方 -> 反方 -> 主持人")
    print("=" * 60)
    print()

    crew = create_debate_crew(llm_client, model)
    summary = crew.kickoff(initial_input=user_input)

    print()
    print("=" * 60)
    print("  辩论总结")
    print("=" * 60)
    print()

    # 保存输出
    output_dir = Path(__file__).parent / "outputs"
    output_dir.mkdir(exist_ok=True)
    output_file = output_dir / "debate_output.md"

    roles = ["技术选型倡导者（正方）", "技术风险审查员（反方）", "技术决策主持人"]
    all_output = f"# 多Agent协作输出 - 技术辩论\n\n## 议题\n\n{user_input}\n\n---\n\n"

    for role in roles:
        output = crew.get_task_output(role)
        if output:
            print(f"\n{'-' * 50}")
            print(f"  [{role}]")
            print(f"{'-' * 50}")
            print()
            preview = output[:1000]
            print(preview)
            all_output += f"## {role}\n\n{output}\n\n---\n\n"

    output_file.write_text(all_output, encoding="utf-8")
    print(f"\n  完整输出已保存到: {output_file}")


def run_retro_demo(llm_client, model: str, user_input: str):
    """运行项目复盘Demo"""
    print()
    print("=" * 60)
    print("  Demo 3: 项目复盘")
    print("  角色: 数据收集员 -> 根因分析师 -> 改进规划师")
    print("=" * 60)
    print()

    crew = create_retro_crew(llm_client, model)
    summary = crew.kickoff(initial_input=user_input)

    print()
    print("=" * 60)
    print("  复盘总结")
    print("=" * 60)
    print()

    output_dir = Path(__file__).parent / "outputs"
    output_dir.mkdir(exist_ok=True)
    output_file = output_dir / "retro_output.md"

    roles = ["数据收集员", "根因分析师", "改进行动规划师"]
    all_output = f"# 多Agent协作输出 - 项目复盘\n\n## 项目情况\n\n{user_input}\n\n---\n\n"

    for role in roles:
        output = crew.get_task_output(role)
        if output:
            print(f"\n{'-' * 50}")
            print(f"  [{role}]")
            print(f"{'-' * 50}")
            print()
            preview = output[:1000]
            print(preview)
            all_output += f"## {role}\n\n{output}\n\n---\n\n"

    output_file.write_text(all_output, encoding="utf-8")
    print(f"\n  完整输出已保存到: {output_file}")


def show_ascii_art():
    """显示简版架构图"""
    print()
    print("  +-----------------------------------------------------+")
    print("  |               多Agent协作系统架构                     |")
    print("  |                                                     |")
    print("  |    +----------+  +----------+  +----------+         |")
    print("  |    |  Agent 1  |->|  Agent 2  |->|  Agent 3  | ...  |")
    print("  |    | (PM)     |  | (架构师)  |  | (开发者) |         |")
    print("  |    +----------+  +----------+  +----------+         |")
    print("  |         |              |              |            |")
    print("  |         v              v              v            |")
    print("  |    +-------------------------------------------+   |")
    print("  |    |         共享上下文 (Task Outputs)           |   |")
    print("  |    +-------------------------------------------+   |")
    print("  |                                                     |")
    print("  |    每个Agent: 角色(Role) + 目标(Goal) + 背景(Story) |")
    print("  |    每个Task:  描述 + 预期输出 + Agent分配           |")
    print("  |    Crew:      Agent集合 + Task集合 + 执行流程       |")
    print("  +-----------------------------------------------------+")
    print()


# ============================================================
# 主入口
# ============================================================

def main():
    print()
    print(f"  API: {os.getenv('OPENAI_BASE_URL', 'https://api.openai.com/v1')}")
    print()

    llm_client, mode, model = get_llm_client()

    show_ascii_art()

    while True:
        choice = select_demo()

        demos = {
            1: ("软件开发团队", run_software_dev_demo),
            2: ("技术辩论队", run_debate_demo),
            3: ("项目复盘", run_retro_demo),
        }

        name, runner = demos[choice]
        user_input = get_user_input(choice)

        if not user_input:
            print("\n  输入不能为空，请重新运行。\n")
            continue

        print(f"\n  正在启动 Demo: {name}")
        print(f"  输入内容: {user_input}")
        print(f"  预计耗时: 1-5 分钟 (取决于API响应速度)")
        print()

        confirm = input("  是否继续? [Y/n]: ").strip().lower()
        if confirm == "n":
            print("  已取消。\n")
            continue

        runner(llm_client, model, user_input)

        print()
        again = input("\n  是否运行另一个Demo? [Y/n]: ").strip().lower()
        if again == "n":
            break

    print("\n  感谢使用！所有输出已保存到 demo/outputs/ 目录。\n")


if __name__ == "__main__":
    main()
