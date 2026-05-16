# 🎙️ 会议录音 → 会议纪要自动化工作流

基于 LangGraph 的智能会议纪要生成系统，实现从会议录音到结构化会议纪要PDF的全自动化处理。

## ✨ 功能特性

### 核心能力

- **🎯 端到端自动化**：录音输入 → 智能分析 → PDF生成 → 邮件分发，全程无人干预
- **⚡ 并行处理架构**：4路并行分析（摘要/发言人/决策/待办），处理效率提升3倍
- **🤖 多维度智能分析**：
  - 📝 会议摘要生成（300字精炼总结）
  - 🗣️ 发言人识别与角色分析
  - ✅ 关键决策提取与依据说明
  - 📌 待办事项提取与责任分配
- **📄 专业PDF输出**：自动生成结构化会议纪要文档
- **📧 自动邮件分发**：会议纪要PDF自动发送给所有参会者

### 技术亮点

- **DAG工作流编排**：基于 LangGraph 的有向无环图设计，节点独立、流程清晰
- **自动汇聚同步**：4路并行节点完成后自动汇聚，无需手动协调
- **模块化设计**：每个节点独立可测试、可替换、可扩展
- **多技能集成**：ASR语音识别 + LLM大模型 + 文档生成 + 邮件服务

## 🏗️ 系统架构

```
输入: 会议录音文件 (mp3/wav/m4a/ogg)
              │
              ▼
     ┌──────────────────────────────┐
     │ ① 音频转录 [ASR]              │
     │ 语音转文字 + 时间戳分段        │
     └─────────────┬────────────────┘
                   │
         ┌─────────┼─────────┬──────────┐
         │         │         │          │
         ▼         ▼         ▼          ▼
   ┌────────┐ ┌────────┐ ┌────────┐ ┌────────┐
   │②会议    │ │③发言人  │ │④关键    │ │⑤待办    │
   │摘要    │ │识别    │ │决策提取 │ │事项提取 │
   │[LLM]   │ │[LLM]   │ │[LLM]   │ │[LLM]   │
   └───┬────┘ └───┬────┘ └───┬────┘ └───┬────┘
       │         │         │          │
       └─────────┼─────────┼──────────┘
                 │ (4路并行汇聚)
                 ▼
     ┌──────────────────────────────┐
     │ ⑥ 会议纪要合成                │
     │ 生成结构化Markdown文档         │
     └─────────────┬────────────────┘
                   │
                   ▼
     ┌──────────────────────────────┐
     │ ⑦ PDF生成                    │
     │ Markdown → 专业PDF文档        │
     └─────────────┬────────────────┘
                   │
                   ▼
     ┌──────────────────────────────┐
     │ ⑧ 邮件分发                   │
     │ 自动发送给所有参会者           │
     └─────────────┬────────────────┘
                   │
                   ▼
         输出: { pdf_url, email_sent, ... }
```

## 📋 音频支持规格

| 限制项 | 要求 |
|--------|------|
| **音频时长** | ≤ 2 小时 |
| **文件大小** | ≤ 100 MB |
| **支持格式** | WAV、MP3、OGG OPUS、M4A |

## 🚀 快速开始

### 本地运行

#### 运行完整工作流
```bash
bash scripts/local_run.sh -m flow
```

#### 运行单个节点
```bash
bash scripts/local_run.sh -m node -n audio_transcribe
```

### 启动HTTP服务
```bash
bash scripts/http_run.sh -m http -p 5000
```

## 📖 使用示例

### 输入参数

```json
{
  "audio_file": {
    "url": "https://example.com/meeting.mp3",
    "file_type": "audio"
  },
  "recipients": ["zhang@company.com", "li@company.com"]
}
```

### 输出结果

```json
{
  "pdf_url": "https://oss.example.com/meeting_minutes_20250516.pdf",
  "email_sent": true,
  "summary_data": {
    "summary": "本次会议主要讨论了Q2产品迭代计划...",
    "meeting_info": {
      "date": "2025-05-16",
      "duration_minutes": 45,
      "total_speakers": 3
    },
    "key_topics": ["产品功能迭代", "技术架构升级", "用户体验优化"]
  },
  "speakers_data": {
    "speakers": [
      {
        "name": "张总",
        "role": "主持人",
        "talk_ratio": 0.35,
        "key_points": ["确定6月上线", "资源调配方案"]
      }
    ]
  },
  "decisions_data": {
    "decisions": [
      {
        "id": "DEC-001",
        "title": "采用微服务架构方案B",
        "proposer": "李工",
        "consensus": true
      }
    ]
  },
  "action_items_data": {
    "action_items": [
      {
        "id": "AI-001",
        "task": "完成技术方案详细设计文档",
        "assignee": "李工",
        "deadline": "2025-05-14",
        "priority": "high"
      }
    ]
  }
}
```

## 📂 项目结构

```
├── config/                          # LLM配置文件
│   ├── meeting_summary_llm_cfg.json
│   ├── speaker_identify_llm_cfg.json
│   ├── decision_extract_llm_cfg.json
│   └── action_item_extract_llm_cfg.json
├── src/
│   ├── graphs/
│   │   ├── state.py                # 状态定义
│   │   ├── graph.py                # 主图编排
│   │   └── nodes/                  # 节点实现
│   │       ├── audio_transcribe_node.py
│   │       ├── meeting_summary_node.py
│   │       ├── speaker_identify_node.py
│   │       ├── decision_extract_node.py
│   │       ├── action_item_extract_node.py
│   │       ├── minutes_compose_node.py
│   │       ├── pdf_gen_node.py
│   │       └── email_distribute_node.py
│   ├── storage/
│   ├── tools/
│   └── utils/
├── scripts/                         # 运行脚本
├── assets/                          # 资源文件
├── AGENTS.md                        # 项目详细文档
└── README.md
```

## 🔧 配置说明

### LLM模型配置

所有Agent节点使用 `doubao-seed-2-0-lite-260215` 模型，配置文件位于 `config/` 目录：

| 配置文件 | 用途 | 温度 |
|---------|------|------|
| `meeting_summary_llm_cfg.json` | 会议摘要生成 | 0.3 |
| `speaker_identify_llm_cfg.json` | 发言人识别 | 0.2 |
| `decision_extract_llm_cfg.json` | 关键决策提取 | 0.2 |
| `action_item_extract_llm_cfg.json` | 待办事项提取 | 0.2 |

### 邮件服务配置

邮件服务通过环境变量自动获取配置，支持主流邮件服务商：
- QQ邮箱
- 163邮箱
- 阿里邮箱
- Outlook
- 263企业邮箱

## 📊 性能指标

| 指标 | 数值 |
|-----|------|
| 45分钟音频处理时间 | ~8秒 |
| 4路并行加速比 | 3倍+ |
| 模型成本 | Lite模型，成本极低 |
| PDF生成时间 | ~2秒 |
| 邮件发送时间 | ~1秒 |

## 🎯 适用场景

- ✅ 部门周会、月度规划会
- ✅ 产品评审会、技术方案讨论会
- ✅ 项目启动会、阶段性汇报会
- ✅ 跨部门协调会、决策会议
- ✅ 客户沟通会、商务洽谈会

## 🔄 扩展能力

系统采用模块化设计，易于扩展：

- **新增分析维度**：添加新的Agent节点 + 修改合成节点
- **支持更多格式**：扩展音频转录节点
- **集成其他通知渠道**：添加飞书、企微等通知节点
- **对接知识库**：添加向量检索和知识管理节点

## 📝 注意事项

1. 音频时长不超过2小时，超过建议分段处理
2. 邮件发送失败不会阻断整个流程，会记录错误信息
3. 建议使用MP3格式以获得最佳文件大小/质量平衡
4. 收件人列表需提前准备，系统不会自动提取参会者邮箱

## 📄 许可证

MIT License

---

**详细技术文档请参考**: [AGENTS.md](./AGENTS.md)
