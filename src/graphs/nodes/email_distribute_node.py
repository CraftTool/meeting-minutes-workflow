# 节点⑧：邮件分发节点
import json
import smtplib
import ssl
import time
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.header import Header
from email.utils import formataddr, formatdate, make_msgid
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_workload_identity import Client
from cozeloop.decorator import observe
from graphs.state import EmailDistributeInput, EmailDistributeOutput


@observe
def email_distribute_node(
    state: EmailDistributeInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> EmailDistributeOutput:
    """
    title: 邮件分发
    desc: 将会议纪要PDF通过邮件发送给所有参会者
    integrations: 邮件
    """
    ctx = runtime.context
    
    # 获取邮件配置
    identity_client = Client()
    email_credential = identity_client.get_integration_credential("integration-email-imap-smtp")
    email_config = json.loads(email_credential)
    
    # 邮件配置
    smtp_server = email_config["smtp_server"]
    smtp_port = email_config["smtp_port"]
    email_account = email_config["account"]
    email_auth_code = email_config["auth_code"]
    
    # 提取摘要信息
    summary_data = state.summary_data
    summary = summary_data.get("summary", "会议纪要已生成，请查看附件。")
    meeting_info = summary_data.get("meeting_info", {})
    meeting_date = meeting_info.get("date", "未知日期")
    
    # 构建邮件内容
    subject = f"会议纪要 - {meeting_date}"
    
    # HTML邮件正文
    html_content = f"""
    <html>
    <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
        <h2 style="color: #2c5282;">📋 会议纪要</h2>
        <p>您好，</p>
        <p>本次会议纪要已生成，主要内容如下：</p>
        
        <div style="background-color: #f7fafc; padding: 15px; border-left: 4px solid #2c5282; margin: 20px 0;">
            <h3 style="margin-top: 0; color: #2c5282;">会议摘要</h3>
            <p>{summary}</p>
        </div>
        
        <p>详细的会议纪要PDF已作为附件发送，请查收。</p>
        
        <p>PDF下载链接：<a href="{state.pdf_url}" style="color: #2c5282;">{state.pdf_url}</a></p>
        
        <hr style="border: 1px solid #e2e8f0; margin: 30px 0;">
        
        <p style="color: #718096; font-size: 12px;">
            此邮件由会议纪要自动生成系统发送，请勿直接回复。
        </p>
    </body>
    </html>
    """
    
    # 构建邮件
    msg = MIMEMultipart("alternative")
    msg["From"] = formataddr(("会议纪要系统", email_account))
    msg["To"] = ", ".join(state.recipients)
    msg["Subject"] = Header(subject, "utf-8")
    msg["Date"] = formatdate(localtime=True)
    msg["Message-ID"] = make_msgid()
    
    # 添加HTML内容
    html_part = MIMEText(html_content, "html", "utf-8")
    msg.attach(html_part)
    
    # 发送邮件
    try:
        ctx_ssl = ssl.create_default_context()
        ctx_ssl.minimum_version = ssl.TLSVersion.TLSv1_2
        
        with smtplib.SMTP_SSL(smtp_server, smtp_port, context=ctx_ssl, timeout=30) as server:
            server.ehlo()
            server.login(email_account, email_auth_code)
            server.sendmail(email_account, state.recipients, msg.as_string())
            server.quit()
        
        return EmailDistributeOutput(email_sent=True)
    
    except Exception as e:
        # 发送失败时记录错误但继续执行
        print(f"邮件发送失败: {str(e)}")
        return EmailDistributeOutput(email_sent=False)
