## 项目概述
- **名称**: 会议录音转会议纪要工作流
- **功能**: 将会议录音自动转录为文字，分析提取关键信息，生成会议纪要PDF并通过邮件分发

## 节点清单

| 节点名 | 文件位置 | 类型 | 功能描述 | 分支逻辑 | 配置文件 |
|-------|---------|------|---------|---------|---------|
| audio_transcribe | `nodes/audio_transcribe_node.py` | task | ASR语音转文字，返回转录文本和分段信息 | → 4路并行 | - |
| meeting_summary | `nodes/meeting_summary_node.py` | agent | 生成300字会议摘要和关键议题 | → minutes_compose | `config/meeting_summary_llm_cfg.json` |
| speaker_identify | `nodes/speaker_identify_node.py` | agent | 识别发言人及其角色、发言占比和关键观点 | → minutes_compose | `config/speaker_identify_llm_cfg.json` |
| decision_extract | `nodes/decision_extract_node.py` | agent | 提取关键决策、决策依据和责任人 | → minutes_compose | `config/decision_extract_llm_cfg.json` |
| action_item_extract | `nodes/action_item_extract_node.py` | agent | 提取待办事项、责任人和截止日期 | → minutes_compose | `config/action_item_extract_llm_cfg.json` |
| minutes_compose | `nodes/minutes_compose_node.py` | task | 合成完整会议纪要Markdown文档 | → pdf_gen | - |
| pdf_gen | `nodes/pdf_gen_node.py` | task | 将Markdown转换为PDF并上传对象存储 | → email_distribute | - |
| email_distribute | `nodes/email_distribute_node.py` | task | 通过邮件发送会议纪要PDF给参会者 | → END | - |

**类型说明**: task(任务节点) / agent(大模型节点) / condition(条件分支) / looparray(列表循环) / loopcond(条件循环)

## 子图清单
本项目无子图

## 技能使用
- **节点 audio_transcribe**: 使用 ASR 技能（语音识别）
- **节点 meeting_summary**: 使用 LLM 技能（大语言模型）
- **节点 speaker_identify**: 使用 LLM 技能（大语言模型）
- **节点 decision_extract**: 使用 LLM 技能（大语言模型）
- **节点 action_item_extract**: 使用 LLM 技能（大语言模型）
- **节点 pdf_gen**: 使用文档生成技能
- **节点 email_distribute**: 使用邮件技能（IMAP/SMTP）

## 工作流架构

```
输入: 会议录音文件 (mp3/wav)
              │
              ▼
     ┌──────────────────────────────┐
     │ ① audio_transcribe [Task]    │
     │ ASR 语音转文字                │
     │ Output: transcript + segments │
     └─────────────┬────────────────┘
                   │
         ┌─────────┼─────────┬──────────┐
         │         │         │          │
         ▼         ▼         ▼          ▼
   ┌────────┐ ┌────────┐ ┌────────┐ ┌────────┐
   │②会议    │ │③发言人  │ │④关键    │ │⑤待办    │
   │摘要    │ │识别    │ │决策提取 │ │事项提取 │
   │[Agent] │ │[Agent] │ │[Agent] │ │[Agent] │
   └───┬────┘ └───┬────┘ └───┬────┘ └───┬────┘
       │         │         │          │
       └─────────┼─────────┼──────────┘
                 │ (4路汇聚)
                 ▼
     ┌──────────────────────────────┐
     │ ⑥ minutes_compose [Task]     │
     │ 合成完整会议纪要 Markdown     │
     └─────────────┬────────────────┘
                   │
                   ▼
     ┌──────────────────────────────┐
     │ ⑦ pdf_gen [Task]             │
     │ Markdown → PDF                │
     └─────────────┬────────────────┘
                   │
                   ▼
     ┌──────────────────────────────┐
     │ ⑧ email_distribute [Task]    │
     │ 发送邮件给参会者              │
     └─────────────┬────────────────┘
                   │
                   ▼
         输出: { pdf_url, email_sent, ... }
```

## 配置文件说明

### LLM配置文件
所有Agent节点使用 `doubao-seed-2-0-lite-260215` 模型，配置包括：
- `config/meeting_summary_llm_cfg.json`: 会议摘要生成（temperature=0.3）
- `config/speaker_identify_llm_cfg.json`: 发言人识别（temperature=0.2）
- `config/decision_extract_llm_cfg.json`: 关键决策提取（temperature=0.2）
- `config/action_item_extract_llm_cfg.json`: 待办事项提取（temperature=0.2）

## 数据流说明

1. **音频输入**: 用户上传会议录音文件（mp3/wav格式）
2. **转录阶段**: ASR将音频转为文本，返回完整转录和分段信息
3. **并行分析**: 4个Agent节点并行分析转录文本，提取不同维度的信息
4. **纪要合成**: 将4个分析结果合并为结构化的Markdown文档
5. **PDF生成**: 将Markdown转换为专业格式的PDF文档
6. **邮件分发**: 将PDF通过邮件发送给所有参会者

## 输出结构

```json
{
  "pdf_url": "https://oss.xxx/meeting_minutes_xxx.pdf",
  "email_sent": true,
  "summary_data": {
    "summary": "会议摘要文本...",
    "meeting_info": {
      "date": "2025-05-07",
      "duration_minutes": 45,
      "total_speakers": 5
    },
    "key_topics": ["议题1", "议题2", "议题3"]
  },
  "speakers_data": {
    "speakers": [...]
  },
  "decisions_data": {
    "decisions": [...]
  },
  "action_items_data": {
    "action_items": [...]
  }
}
```

## 注意事项

1. **音频要求**: 支持mp3/wav/ogg/m4a格式，时长≤2小时，大小≤100MB
2. **邮件配置**: 需要在环境变量中配置邮件服务的IMAP/SMTP凭证
3. **并行执行**: 4个分析节点并行执行，提升处理效率
4. **错误处理**: 邮件发送失败不会阻断整个流程，会记录错误信息
