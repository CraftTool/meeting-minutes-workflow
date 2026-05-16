# 节点⑥：会议纪要合成节点
import json
from datetime import datetime
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from graphs.state import MinutesComposeInput, MinutesComposeOutput


def minutes_compose_node(
    state: MinutesComposeInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> MinutesComposeOutput:
    """
    title: 会议纪要合成
    desc: 将会议摘要、发言人、决策和待办事项合成为完整的会议纪要Markdown文档
    integrations: 无
    """
    ctx = runtime.context
    
    # 提取数据
    summary_data = state.summary_data
    speakers_data = state.speakers_data
    decisions_data = state.decisions_data
    action_items_data = state.action_items_data
    
    # 获取基本信息
    meeting_info = summary_data.get("meeting_info", {})
    meeting_date = meeting_info.get("date", datetime.now().strftime("%Y-%m-%d"))
    duration_minutes = meeting_info.get("duration_minutes", 0)
    total_speakers = meeting_info.get("total_speakers", 0)
    summary = summary_data.get("summary", "")
    key_topics = summary_data.get("key_topics", [])
    
    # 获取发言人列表
    speakers = speakers_data.get("speakers", [])
    
    # 获取决策列表
    decisions = decisions_data.get("decisions", [])
    
    # 获取待办事项列表
    action_items = action_items_data.get("action_items", [])
    
    # 构建Markdown内容
    md_lines = []
    
    # 标题
    md_lines.append("# 📋 会议纪要")
    md_lines.append(f"\n**日期**: {meeting_date}")
    if duration_minutes > 0:
        md_lines.append(f"**时长**: {duration_minutes} 分钟")
    if total_speakers > 0:
        md_lines.append(f"**参会人数**: {total_speakers} 人")
    md_lines.append("")
    
    # 会议摘要
    md_lines.append("## 📝 会议摘要")
    md_lines.append(f"\n{summary}")
    
    # 关键议题
    if key_topics:
        md_lines.append("\n### 关键议题")
        for topic in key_topics:
            md_lines.append(f"- {topic}")
    md_lines.append("")
    
    # 发言人及发言要点
    if speakers:
        md_lines.append("## 🗣️ 发言人及发言要点")
        md_lines.append(f"\n共 {len(speakers)} 位发言人：\n")
        for speaker in speakers:
            name = speaker.get("name", "未知")
            role = speaker.get("role", "")
            talk_ratio = speaker.get("talk_ratio", 0)
            key_points = speaker.get("key_points", [])
            
            md_lines.append(f"### {name}")
            if role:
                md_lines.append(f"- **角色**: {role}")
            if talk_ratio > 0:
                md_lines.append(f"- **发言占比**: {talk_ratio * 100:.1f}%")
            
            if key_points:
                md_lines.append("- **关键观点**:")
                for point in key_points:
                    md_lines.append(f"  - {point}")
            md_lines.append("")
    
    # 关键决策
    if decisions:
        md_lines.append("## ✅ 关键决策")
        md_lines.append(f"\n共 {len(decisions)} 项决策：\n")
        for decision in decisions:
            dec_id = decision.get("id", "")
            title = decision.get("title", "")
            proposer = decision.get("proposer", "")
            basis = decision.get("basis", "")
            consensus = decision.get("consensus", True)
            
            md_lines.append(f"### {dec_id}: {title}")
            if proposer:
                md_lines.append(f"- **提出者**: {proposer}")
            if basis:
                md_lines.append(f"- **决策依据**: {basis}")
            md_lines.append(f"- **是否达成共识**: {'✓ 是' if consensus else '✗ 否'}")
            md_lines.append("")
    
    # 待办事项
    if action_items:
        md_lines.append("## 📌 待办事项")
        md_lines.append(f"\n共 {len(action_items)} 项待办：\n")
        
        # 按优先级分组
        high_priority = [a for a in action_items if a.get("priority") == "high"]
        medium_priority = [a for a in action_items if a.get("priority") == "medium"]
        low_priority = [a for a in action_items if a.get("priority") == "low"]
        
        # 高优先级
        if high_priority:
            md_lines.append("### 🔴 高优先级")
            for item in high_priority:
                item_id = item.get("id", "")
                task = item.get("task", "")
                assignee = item.get("assignee", "")
                deadline = item.get("deadline", "")
                
                md_lines.append(f"- **{item_id}**: {task}")
                if assignee:
                    md_lines.append(f"  - 责任人: {assignee}")
                if deadline:
                    md_lines.append(f"  - 截止日期: {deadline}")
            md_lines.append("")
        
        # 中优先级
        if medium_priority:
            md_lines.append("### 🟡 中优先级")
            for item in medium_priority:
                item_id = item.get("id", "")
                task = item.get("task", "")
                assignee = item.get("assignee", "")
                deadline = item.get("deadline", "")
                
                md_lines.append(f"- **{item_id}**: {task}")
                if assignee:
                    md_lines.append(f"  - 责任人: {assignee}")
                if deadline:
                    md_lines.append(f"  - 截止日期: {deadline}")
            md_lines.append("")
        
        # 低优先级
        if low_priority:
            md_lines.append("### 🟢 低优先级")
            for item in low_priority:
                item_id = item.get("id", "")
                task = item.get("task", "")
                assignee = item.get("assignee", "")
                deadline = item.get("deadline", "")
                
                md_lines.append(f"- **{item_id}**: {task}")
                if assignee:
                    md_lines.append(f"  - 责任人: {assignee}")
                if deadline:
                    md_lines.append(f"  - 截止日期: {deadline}")
            md_lines.append("")
    
    # 附录：完整转录
    if state.transcript:
        md_lines.append("---")
        md_lines.append("\n## 📎 附录：完整转录")
        md_lines.append(f"\n{state.transcript}")
    
    # 组合Markdown内容
    minutes_content = "\n".join(md_lines)
    
    return MinutesComposeOutput(minutes_content=minutes_content)
