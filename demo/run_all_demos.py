"""
run_all_demos.py - 一键运行全部5个Demo（模拟模式）
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))

os.environ["OPENAI_API_KEY"] = ""  # force SIM mode

from demo_crew import (
    get_llm_client,
    create_software_dev_crew,
    create_debate_crew,
    create_retro_crew,
    create_orchestrator_crew,
    create_adversarial_crew,
    create_accountability_crew,
)

SEP = "=" * 60

def print_output(roles, crew_instance, max_chars=800):
    """通用输出打印"""
    for role in roles:
        output = crew_instance.get_task_output(role)
        if output:
            print("\n" + "-" * 50)
            print("  [%s]" % role)
            print("-" * 50)
            print(output[:max_chars])
            if len(output) > max_chars:
                print("\n  ...(剩余 %d 字符)" % (len(output) - max_chars))

llm_client, mode, model = get_llm_client()

# ── Demo 1: 软件开发团队（流水线模式）──
print("\n" + SEP)
print("  Demo 1: 软件开发团队（流水线模式）")
print("  角色: 产品经理 -> 架构师 -> 开发者 -> 审查者")
print(SEP + "\n")

crew = create_software_dev_crew(llm_client, model)
crew.kickoff("实现一个任务看板系统，支持拖拽排序、多用户协作、通知提醒")
print_output(
    ["资深产品经理", "系统架构师", "高级开发工程师", "高级代码审查员"],
    crew, 1000
)

# ── Demo 2: 技术辩论队（专家评审模式）──
print("\n\n" + SEP)
print("  Demo 2: 技术辩论队（专家评审模式）")
print("  角色: 正方 -> 反方 -> 主持人")
print(SEP + "\n")

llm2, _, _ = get_llm_client()
crew2 = create_debate_crew(llm2, model)
crew2.kickoff("新项目应该用 FastAPI 还是 Django？")
print_output(
    ["技术选型倡导者（正方）", "技术风险审查员（反方）", "技术决策主持人"],
    crew2, 800
)

# ── Demo 3: 项目复盘（流水线分析模式）──
print("\n\n" + SEP)
print("  Demo 3: 项目复盘（流水线分析模式）")
print("  角色: 数据收集员 -> 根因分析师 -> 改进规划师")
print(SEP + "\n")

llm3, _, _ = get_llm_client()
crew3 = create_retro_crew(llm3, model)
crew3.kickoff("用户系统在高峰期频繁超时，测试环境正常，生产环境P99延迟达5.2秒")
print_output(
    ["数据收集员", "根因分析师", "改进行动规划师"],
    crew3, 800
)

# ── Demo 4: 编排器模式（5 Agent + 主AI协调）──
print("\n\n" + SEP)
print("  Demo 4: 编排器模式（主AI + 4个子AI）")
print("  角色: 编排器 -> 需求/数据AI -> 架构AI -> 编码AI -> 测试AI -> 编排器聚合")
print(SEP + "\n")

llm4, _, _ = get_llm_client()
crew4 = create_orchestrator_crew(llm4, model)
crew4.kickoff("开发一个用户注册登录模块，支持邮箱注册、JWT认证、密码重置")
print_output(
    ["编排器AI (Master)", "需求/数据AI", "架构AI", "编码AI", "测试AI"],
    crew4, 900
)

# ── Demo 5: 对抗验证模式（生成→攻击→修复→复审）──
print("\n\n" + SEP)
print("  Demo 5: 对抗验证模式（产出AI vs 验证AI）")
print("  角色: 产出AI -> 验证AI(审计) -> 产出AI(修复) -> 验证AI(复审)")
print(SEP + "\n")

llm5, _, _ = get_llm_client()
crew5 = create_adversarial_crew(llm5, model)
crew5.kickoff("实现一个Stripe支付回调接口，需要处理支付成功的webhook事件")
print_output(
    ["产出AI", "验证AI"],
    crew5, 1000
)

# ── Demo 6: 责任链模式（4层AI角色 + 职责分离 + 交接证书）──
print("\n\n" + SEP)
print("  Demo 6: AI责任链（职责分离 + AI身份戳 + 交接证书）")
print("  角色: AI主管 -> 阶段经理 -> 执行者 -> 验证者")
print("  核心: 执行者 ≠ 验证者（强制身份隔离）")
print(SEP + "\n")

llm6, _, _ = get_llm_client()
crew6 = create_accountability_crew(llm6, model)
crew6.kickoff("实现用户注册API，确保执行者与验证者分离")
print_output(
    ["AI主管 (Project AI Lead)", "阶段AI经理 (Stage AI Manager)",
     "任务AI执行者 (Task AI Executor)", "验证AI (Independent Validator)"],
    crew6, 900
)

print("\n\n" + SEP)
print("  ALL DEMOS COMPLETE!")
print(SEP)
print()
print("  6个Demo全部执行完毕（模拟模式）")
print()
print("  Demo对照表:")
print("  ┌──────┬──────────────────────┬──────────────────────┐")
print("  │ Demo │ 模式                  │ 对应文档8 §3.2         │")
print("  ├──────┼──────────────────────┼──────────────────────┤")
print("  │ 1    │ 软件开发团队(流水线)   │ 模式D: 流水线模式      │")
print("  │ 2    │ 技术辩论队(专家评审)   │ 模式B: 专家评审模式     │")
print("  │ 3    │ 项目复盘(流水线分析)  │ 模式D: 流水线模式      │")
print("  │ 4    │ 编排器模式           │ 模式A: 编排器模式      │")
print("  │ 5    │ 对抗验证模式         │ 模式C: 对抗验证模式     │")
print("  │ 6    │ AI责任链(新增)       │ 文档3: AI人员配置框架     │")
print("  └──────┴──────────────────────┴──────────────────────┘")
print()
print("  如需真实AI输出:")
print("  1. 编辑 demo/.env，填入你的 API Key")
print("  2. 运行: python demo/run_demo.py")
print()
