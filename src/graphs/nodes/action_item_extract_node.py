# 节点⑤：待办事项提取节点
import os
import json
from jinja2 import Template
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import LLMClient
from langchain_core.messages import SystemMessage, HumanMessage
from graphs.state import ActionItemExtractInput, ActionItemExtractOutput


def action_item_extract_node(
    state: ActionItemExtractInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> ActionItemExtractOutput:
    """
    title: 待办事项提取
    desc: 从会议转录文本中提取待办事项、责任人和截止日期
    integrations: 大语言模型
    """
    ctx = runtime.context
    
    # 读取配置文件
    cfg_file = os.path.join(
        os.getenv("COZE_WORKSPACE_PATH", ""),
        config.get("metadata", {}).get("llm_cfg", "config/action_item_extract_llm_cfg.json")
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
        temperature=llm_config.get("temperature", 0.2),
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
        action_items_data = json.loads(response_text)
    except json.JSONDecodeError:
        import re
        json_match = re.search(r'\{[\s\S]*\}', response_text)
        if json_match:
            try:
                action_items_data = json.loads(json_match.group())
            except json.JSONDecodeError:
                action_items_data = {"action_items": []}
        else:
            action_items_data = {"action_items": []}
    
    return ActionItemExtractOutput(action_items_data=action_items_data)
