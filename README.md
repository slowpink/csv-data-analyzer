# 大模型CSV数据分析系统

基于Code Interpreter思想实现的智能数据分析系统。该系统能够读取CSV文件，理解自然语言分析请求，自动生成并执行Python代码，支持多轮关联问题分析和自动纠错。

**支持的大模型**：
- 通义千问（DashScope） - 推荐国内用户使用
- OpenAI（GPT-3.5/GPT-4）

## 功能特性

- **CSV数据读取与预处理**：自动处理Sales列的货币格式和Rating列的百分号格式
- **自然语言交互**：接受命令行输入的数据分析请求
- **智能代码生成**：使用大模型（通义千问/GPT）生成Python代码
- **自动纠错**：代码执行失败时自动反馈给大模型进行修正（最多3次）
- **安全执行**：在隔离环境中执行代码，避免主程序崩溃
- **结果解释**：基于执行结果生成自然语言分析报告
- **多轮对话**：支持基于历史对话的关联问题分析
- **美观界面**：使用Rich库美化命令行输出
- **日志记录**：完整记录系统运行过程

## 系统架构

系统采用模块化设计，包含以下核心模块：

1. **数据读取模块** (DataReader)：读取和预处理CSV文件
2. **对话历史管理** (ConversationHistory)：管理多轮对话的上下文
3. **大模型调用模块** (LLMClient)：支持通义千问和OpenAI
4. **代码执行模块** (CodeExecutor)：安全执行生成的Python代码
5. **代码纠错模块** (CodeCorrector)：自动修复执行错误的代码
6. **日志模块** (Logger)：记录系统运行日志

## 环境要求

- Python 3.9+
- 通义千问API Key 或 OpenAI API Key

## 安装步骤

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

复制环境变量模板并填入您的API密钥：

```bash
cp .env.example .env
```

编辑`.env`文件，选择以下其中一种配置方式：

**方式一：使用通义千问（推荐国内用户）**
```env
# 通义千问配置
DASHSCOPE_API_KEY=sk-your-actual-dashscope-api-key-here
QWEN_MODEL=qwen-plus

# OpenAI配置（留空或注释掉）
# OPENAI_API_KEY=...
```

**方式二：使用OpenAI**
```env
# OpenAI配置
OPENAI_API_KEY=sk-your-actual-openai-api-key-here
OPENAI_API_BASE=https://api.openai.com/v1
OPENAI_MODEL=gpt-3.5-turbo

# 通义千问配置（留空或注释掉）
# DASHSCOPE_API_KEY=...
```

**重要**：
- 优先使用通义千问（如果配置了DASHSCOPE_API_KEY）
- 请将API密钥替换为您自己的密钥

### 3. 获取API密钥

**通义千问**：
1. 访问 https://dashscope.console.aliyun.com/
2. 注册/登录阿里云账号
3. 创建API Key
4. 新用户有免费额度

**OpenAI**：
1. 访问 https://platform.openai.com/
2. 注册/登录账号
3. 进入 API Keys 页面创建密钥

## 使用方法

### 运行系统

```bash
python main.py
```

### 交互流程

1. **输入CSV文件路径**：系统启动后会提示输入CSV文件路径
   ```
   请输入CSV文件路径: 大模型实习项目测试.csv
   ```

2. **输入分析问题**：数据加载成功后，可以输入自然语言分析问题
   ```
   请输入分析问题: 分析Clothing随时间变化的总销售额趋势
   ```

3. **查看结果**：系统会显示：
   - 生成的Python代码
   - 代码执行结果
   - 大模型的分析解释

4. **继续提问**：可以基于之前的分析结果继续提出关联问题

5. **退出系统**：输入`exit`退出

## 测试用例

项目包含3个关联性测试问题：

### 问题1：分析Clothing随时间变化的总销售额趋势

```
请输入分析问题: 分析Clothing随时间变化的总销售额趋势，并绘制趋势图
```

**预期结果**：
- 生成按年份分组计算Clothing总销售额的代码
- 绘制销售额趋势折线图
- 返回自然语言的趋势描述

### 问题2：对Bikes进行同样的分析

```
请输入分析问题: 对Bikes进行同样的销售额趋势分析并绘图
```

**预期结果**：
- 复用问题1的分析逻辑
- 生成针对Bikes类别的趋势分析代码
- 绘制Bikes销售额趋势图

### 问题3：对比分析

```
请输入分析问题: 哪些年份Components的总销售额比Accessories的总销售额高？
```

**预期结果**：
- 按年份分组计算两个类别的销售额
- 进行数值对比
- 返回符合条件的年份和差值

## 项目结构

```
.
├── main.py                 # 主程序（包含所有核心模块）
├── demo.py                # 演示程序（无需API Key）
├── requirements.txt        # 依赖库列表
├── .env.example          # 环境变量模板
├── .env                  # 环境变量配置（需自行创建）
├── README.md             # 项目说明文档
├── 快速启动指南.md       # 快速上手指南
├── 项目完成总结.md       # 项目完成情况
├── data_analysis.log     # 运行日志（自动生成）
├── 大模型实习项目测试.csv  # 测试数据
└── *.png                # 生成的图表（执行过程中生成）
```

## 核心模块说明

### ConversationHistory（对话历史管理）

存储多轮对话的完整上下文，包括：
- CSV数据（DataFrame）
- 用户问题列表
- 生成的代码列表
- 执行结果列表
- 大模型解释列表
- 错误信息列表

### LLMClient（大模型调用）

支持两种API提供商：
- **通义千问**：使用DashScope SDK调用
- **OpenAI**：使用OpenAI SDK调用

提供两个核心功能：
- `generate_code()`：根据问题和历史生成Python代码
- `explain_result()`：根据执行结果生成自然语言解释

### CodeExecutor（代码执行）

- 在隔离的命名空间中执行代码
- 捕获标准输出和错误信息
- 自动注入必要的库（pandas, matplotlib等）

### CodeCorrector（代码纠错）

- 最多尝试3次纠错
- 将错误信息反馈给大模型
- 自动重试直到成功或达到最大次数

## 注意事项

1. **API密钥安全**：
   - 不要将`.env`文件提交到版本控制系统
   - 确保`.env`在`.gitignore`中

2. **代码执行安全**：
   - 系统使用`exec()`执行代码，请在可信环境中运行
   - 不要执行来源不明的CSV文件

3. **API调用限制**：
   - 通义千问新用户有免费额度
   - OpenAI需付费使用
   - 注意查看API使用量和费用

4. **数据格式**：
   - 系统会自动处理Sales列的`$`符号和逗号
   - 会自动处理Rating列的`%`符号
   - 确保CSV文件使用UTF-8编码

## 故障排除

### 问题：大模型客户端初始化失败

**解决方案**：
- 检查`.env`文件中的API密钥是否正确
- 确保API密钥有效且有余额
- 检查网络连接
- 确认已安装对应的SDK（`pip install dashscope` 或 `pip install openai`）

### 问题：代码执行错误

**解决方案**：
- 系统会自动尝试纠错（最多3次）
- 查看日志文件`data_analysis.log`了解详细错误信息
- 检查CSV数据格式是否正确

### 问题：图表无法显示

**解决方案**：
- 图表会自动保存为PNG文件
- 检查执行结果中的文件路径
- 确保有文件写入权限

## 测试数据说明

CSV文件包含以下字段：

| 字段 | 说明 |
|------|------|
| Year | 销售年份 (2015-2017) |
| Category | 产品类别 (Bikes, Components, Clothing, Accessories) |
| Product | 产品名称 |
| Sales | 销售额 |
| Rating | 评分 |

## 技术栈

- **Python 3.9+**：主要开发语言
- **pandas**：数据处理和分析
- **dashscope**：通义千问API调用
- **openai**：OpenAI API调用
- **matplotlib**：数据可视化
- **rich**：命令行界面美化
- **python-dotenv**：环境变量管理

## 演示模式

如果没有API密钥，可以先运行演示模式查看系统功能：

```bash
pip install pandas matplotlib rich
python demo.py
```

## 许可证

本项目仅用于学习和测试目的。

---

**祝您使用愉快！**
