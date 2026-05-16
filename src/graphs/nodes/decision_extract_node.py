# 节点④：关键决策提取节点
import os
import json
from jinja2 import Template
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import LLMClient
from langchain_core.messages import SystemMessage, HumanMessage
from graphs.state import DecisionExtractInput, DecisionExtractOutput


def decision_extract_node(
    state: DecisionExtractInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> DecisionExtractOutput:
    """
    title: 关键决策提取
    desc: 从会议转录文本中提取关键决策、决策依据和责任人
    integrations: 大语言模型
    """
    ctx = runtime.context
    
    # 读取配置文件
    cfg_file = os.path.join(
        os.getenv("COZE_WORKSPACE_PATH", ""),
        config.get("metadata", {}).get("llm_cfg", "config/decision_extract_llm_cfg.json")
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
        decisions_data = json.loads(response_text)
    except json.JSONDecodeError:
        import re
        json_match = re.search(r'\{[\s\S]*\}', response_text)
        if json_match:
            try:
                decisions_data = json.loads(json_match.group())
            except json.JSONDecodeError:
                decisions_data = {"decisions": []}
        else:
            decisions_data = {"decisions": []}
    
    return DecisionExtractOutput(decisions_data=decisions_data)
