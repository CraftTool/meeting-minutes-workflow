# 节点②：会议摘要节点
import os
import json
from jinja2 import Template
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import LLMClient
from langchain_core.messages import SystemMessage, HumanMessage
from graphs.state import MeetingSummaryInput, MeetingSummaryOutput


def meeting_summary_node(
    state: MeetingSummaryInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> MeetingSummaryOutput:
    """
    title: 会议摘要
    desc: 分析会议转录文本，生成300字左右的精炼摘要和关键议题
    integrations: 大语言模型
    """
    ctx = runtime.context
    
    # 读取配置文件
    cfg_file = os.path.join(
        os.getenv("COZE_WORKSPACE_PATH", ""),
        config.get("metadata", {}).get("llm_cfg", "config/meeting_summary_llm_cfg.json")
    )
    with open(cfg_file, 'r', encoding='utf-8') as fd:
        _cfg = json.load(fd)
    
    llm_config = _cfg.get("config", {})
    sp = _cfg.get("sp", "")
    up = _cfg.get("up", "")
    
    # 使用jinja2模板渲染用户提示词
    up_tpl = Template(up)
    user_prompt = up_tpl.render(transcript=state.transcript)
    
    # 初始化LLM客户端
    llm_client = LLMClient(ctx=ctx)
    
    # 构建消息
    messages = [
        SystemMessage(content=sp),
        HumanMessage(content=user_prompt)
    ]
    
    # 调用LLM
    response = llm_client.invoke(
        messages=messages,
        model=llm_config.get("model", "doubao-seed-2-0-lite-260215"),
        temperature=llm_config.get("temperature", 0.3),
        max_completion_tokens=llm_config.get("max_completion_tokens", 4096)
    )
    
    # 解析响应
    response_text = response.content
    if isinstance(response_text, list):
        response_text = " ".join([
            item.get("text", "") if isinstance(item, dict) else str(item)
            for item in response_text
        ])
    
    # 提取JSON部分
    try:
        # 尝试直接解析
        summary_data = json.loads(response_text)
    except json.JSONDecodeError:
        # 尝试提取JSON块
        import re
        json_match = re.search(r'\{[\s\S]*\}', response_text)
        if json_match:
            try:
                summary_data = json.loads(json_match.group())
            except json.JSONDecodeError:
                # 如果仍然失败，返回默认结构
                summary_data = {
                    "summary": response_text[:300],
                    "meeting_info": {
                        "date": "未知",
                        "duration_minutes": 0,
                        "total_speakers": 0
                    },
                    "key_topics": []
                }
        else:
            summary_data = {
                "summary": response_text[:300],
                "meeting_info": {
                    "date": "未知",
                    "duration_minutes": 0,
                    "total_speakers": 0
                },
                "key_topics": []
            }
    
    return MeetingSummaryOutput(summary_data=summary_data)
