# 状态定义：全局状态、图出入参、节点出入参
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
from utils.file.file import File


# ==================== 全局状态定义 ====================
class GlobalState(BaseModel):
    """会议纪要工作流全局状态"""
    audio_file: File = Field(..., description="上传的会议录音文件")
    recipients: List[str] = Field(default=[], description="邮件收件人列表")
    
    transcript: str = Field(default="", description="音频转录文本")
    segments: List[Dict[str, Any]] = Field(default=[], description="音频分段信息")
    audio_duration: int = Field(default=0, description="音频时长（毫秒）")
    
    summary_data: Dict[str, Any] = Field(default={}, description="会议摘要数据")
    speakers_data: Dict[str, Any] = Field(default={}, description="发言人识别数据")
    decisions_data: Dict[str, Any] = Field(default={}, description="关键决策数据")
    action_items_data: Dict[str, Any] = Field(default={}, description="待办事项数据")
    
    minutes_content: str = Field(default="", description="会议纪要Markdown内容")
    pdf_url: str = Field(default="", description="PDF下载链接")
    email_sent: bool = Field(default=False, description="邮件是否发送成功")


# ==================== 图出入参定义 ====================
class GraphInput(BaseModel):
    """工作流输入参数"""
    audio_file: File = Field(..., description="上传的会议录音文件")
    recipients: List[str] = Field(default=[], description="邮件收件人列表")


class GraphOutput(BaseModel):
    """工作流输出参数"""
    pdf_url: str = Field(..., description="PDF下载链接")
    email_sent: bool = Field(default=False, description="邮件是否发送成功")
    summary_data: Dict[str, Any] = Field(default={}, description="会议摘要数据")
    speakers_data: Dict[str, Any] = Field(default={}, description="发言人识别数据")
    decisions_data: Dict[str, Any] = Field(default={}, description="关键决策数据")
    action_items_data: Dict[str, Any] = Field(default={}, description="待办事项数据")


# ==================== 节点①：音频转录 ====================
class AudioTranscribeInput(BaseModel):
    """音频转录节点输入"""
    audio_file: File = Field(..., description="会议录音文件")


class AudioTranscribeOutput(BaseModel):
    """音频转录节点输出"""
    transcript: str = Field(..., description="转录文本")
    segments: List[Dict[str, Any]] = Field(default=[], description="音频分段信息")
    audio_duration: int = Field(default=0, description="音频时长（毫秒）")


# ==================== 节点②：会议摘要 ====================
class MeetingSummaryInput(BaseModel):
    """会议摘要节点输入"""
    transcript: str = Field(..., description="会议转录文本")


class MeetingSummaryOutput(BaseModel):
    """会议摘要节点输出"""
    summary_data: Dict[str, Any] = Field(..., description="会议摘要数据")


# ==================== 节点③：发言人识别 ====================
class SpeakerIdentifyInput(BaseModel):
    """发言人识别节点输入"""
    transcript: str = Field(..., description="会议转录文本")
    segments: List[Dict[str, Any]] = Field(default=[], description="音频分段信息")


class SpeakerIdentifyOutput(BaseModel):
    """发言人识别节点输出"""
    speakers_data: Dict[str, Any] = Field(..., description="发言人识别数据")


# ==================== 节点④：关键决策提取 ====================
class DecisionExtractInput(BaseModel):
    """关键决策提取节点输入"""
    transcript: str = Field(..., description="会议转录文本")


class DecisionExtractOutput(BaseModel):
    """关键决策提取节点输出"""
    decisions_data: Dict[str, Any] = Field(..., description="关键决策数据")


# ==================== 节点⑤：待办事项提取 ====================
class ActionItemExtractInput(BaseModel):
    """待办事项提取节点输入"""
    transcript: str = Field(..., description="会议转录文本")


class ActionItemExtractOutput(BaseModel):
    """待办事项提取节点输出"""
    action_items_data: Dict[str, Any] = Field(..., description="待办事项数据")


# ==================== 节点⑥：会议纪要合成 ====================
class MinutesComposeInput(BaseModel):
    """会议纪要合成节点输入"""
    summary_data: Dict[str, Any] = Field(default={}, description="会议摘要数据")
    speakers_data: Dict[str, Any] = Field(default={}, description="发言人识别数据")
    decisions_data: Dict[str, Any] = Field(default={}, description="关键决策数据")
    action_items_data: Dict[str, Any] = Field(default={}, description="待办事项数据")
    transcript: str = Field(default="", description="会议转录文本")


class MinutesComposeOutput(BaseModel):
    """会议纪要合成节点输出"""
    minutes_content: str = Field(..., description="会议纪要Markdown内容")


# ==================== 节点⑦：PDF生成 ====================
class PdfGenInput(BaseModel):
    """PDF生成节点输入"""
    minutes_content: str = Field(..., description="会议纪要Markdown内容")


class PdfGenOutput(BaseModel):
    """PDF生成节点输出"""
    pdf_url: str = Field(..., description="PDF下载链接")


# ==================== 节点⑧：邮件分发 ====================
class EmailDistributeInput(BaseModel):
    """邮件分发节点输入"""
    pdf_url: str = Field(..., description="PDF下载链接")
    recipients: List[str] = Field(default=[], description="收件人列表")
    summary_data: Dict[str, Any] = Field(default={}, description="会议摘要数据")


class EmailDistributeOutput(BaseModel):
    """邮件分发节点输出"""
    email_sent: bool = Field(..., description="邮件是否发送成功")
