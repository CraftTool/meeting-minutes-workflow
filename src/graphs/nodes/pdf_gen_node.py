# 节点⑦：PDF生成节点
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import DocumentGenerationClient, PDFConfig
from graphs.state import PdfGenInput, PdfGenOutput


def pdf_gen_node(
    state: PdfGenInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> PdfGenOutput:
    """
    title: PDF生成
    desc: 将会议纪要Markdown转换为PDF文档并上传到对象存储
    integrations: 文档生成
    """
    ctx = runtime.context
    
    # 配置PDF生成参数
    pdf_config = PDFConfig(
        page_size="A4",
        left_margin=72,
        right_margin=72,
        top_margin=72,
        bottom_margin=18
    )
    
    # 初始化文档生成客户端
    doc_client = DocumentGenerationClient(pdf_config=pdf_config)
    
    # 生成PDF（title必须为英文，用于文件名）
    pdf_url = doc_client.create_pdf_from_markdown(
        markdown_content=state.minutes_content,
        title="meeting_minutes"
    )
    
    return PdfGenOutput(pdf_url=pdf_url)
