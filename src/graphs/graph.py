# 主图编排：会议纪要工作流
from langgraph.graph import StateGraph, END
from graphs.state import (
    GlobalState,
    GraphInput,
    GraphOutput
)

# 导入所有节点函数
from graphs.nodes.audio_transcribe_node import audio_transcribe_node
from graphs.nodes.meeting_summary_node import meeting_summary_node
from graphs.nodes.speaker_identify_node import speaker_identify_node
from graphs.nodes.decision_extract_node import decision_extract_node
from graphs.nodes.action_item_extract_node import action_item_extract_node
from graphs.nodes.minutes_compose_node import minutes_compose_node
from graphs.nodes.pdf_gen_node import pdf_gen_node
from graphs.nodes.email_distribute_node import email_distribute_node


# 创建状态图
builder = StateGraph(
    GlobalState,
    input_schema=GraphInput,
    output_schema=GraphOutput
)

# ==================== 添加节点 ====================

# 节点①：音频转录（Task节点）
builder.add_node("audio_transcribe", audio_transcribe_node)

# 节点②-⑤：4个Agent节点（并行执行）
builder.add_node(
    "meeting_summary",
    meeting_summary_node,
    metadata={
        "type": "agent",
        "llm_cfg": "config/meeting_summary_llm_cfg.json"
    }
)

builder.add_node(
    "speaker_identify",
    speaker_identify_node,
    metadata={
        "type": "agent",
        "llm_cfg": "config/speaker_identify_llm_cfg.json"
    }
)

builder.add_node(
    "decision_extract",
    decision_extract_node,
    metadata={
        "type": "agent",
        "llm_cfg": "config/decision_extract_llm_cfg.json"
    }
)

builder.add_node(
    "action_item_extract",
    action_item_extract_node,
    metadata={
        "type": "agent",
        "llm_cfg": "config/action_item_extract_llm_cfg.json"
    }
)

# 节点⑥：会议纪要合成（Task节点）
builder.add_node("minutes_compose", minutes_compose_node)

# 节点⑦：PDF生成（Task节点）
builder.add_node("pdf_gen", pdf_gen_node)

# 节点⑧：邮件分发（Task节点）
builder.add_node("email_distribute", email_distribute_node)


# ==================== 编排边（工作流） ====================

# 设置入口点
builder.set_entry_point("audio_transcribe")

# 音频转录 -> 4路并行
builder.add_edge("audio_transcribe", "meeting_summary")
builder.add_edge("audio_transcribe", "speaker_identify")
builder.add_edge("audio_transcribe", "decision_extract")
builder.add_edge("audio_transcribe", "action_item_extract")

# 4路汇聚 -> 会议纪要合成
builder.add_edge(
    ["meeting_summary", "speaker_identify", "decision_extract", "action_item_extract"],
    "minutes_compose"
)

# 会议纪要合成 -> PDF生成
builder.add_edge("minutes_compose", "pdf_gen")

# PDF生成 -> 邮件分发
builder.add_edge("pdf_gen", "email_distribute")

# 邮件分发 -> 结束
builder.add_edge("email_distribute", END)


# ==================== 编译图 ====================

main_graph = builder.compile()
