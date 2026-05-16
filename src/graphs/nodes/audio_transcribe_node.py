# 节点①：音频转录节点 - ASR语音转文字
import json
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import ASRClient
from graphs.state import AudioTranscribeInput, AudioTranscribeOutput


def audio_transcribe_node(
    state: AudioTranscribeInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> AudioTranscribeOutput:
    """
    title: 音频转录
    desc: 使用ASR将会议录音转换为文本，返回转录文本和分段信息
    integrations: ASR
    """
    ctx = runtime.context
    
    # 初始化ASR客户端
    asr_client = ASRClient(ctx=ctx)
    
    # 获取音频URL
    audio_url = state.audio_file.url
    
    # 调用ASR识别
    # ASRClient.recognize返回 (text, data) 元组
    text, data = asr_client.recognize(
        uid="meeting_user",
        url=audio_url
    )
    
    # 提取分段信息
    result = data.get("result", {})
    utterances = result.get("utterances", [])
    audio_duration = result.get("duration", 0)
    
    # 格式化分段信息
    segments = []
    for utterance in utterances:
        segment = {
            "text": utterance.get("text", ""),
            "start_time": utterance.get("start_time", 0),
            "end_time": utterance.get("end_time", 0)
        }
        segments.append(segment)
    
    return AudioTranscribeOutput(
        transcript=text,
        segments=segments,
        audio_duration=audio_duration
    )
