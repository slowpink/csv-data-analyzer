#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
大模型CSV数据分析系统
基于OpenAI Code Interpreter思想实现的智能数据分析系统
"""

import os
import sys
import logging
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime
from typing import List, Dict, Optional, Any
from io import StringIO
import traceback
from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.syntax import Syntax
from rich import print as rprint

# 尝试导入通义千问SDK
try:
    import dashscope
    DASHSCOPE_AVAILABLE = True
except ImportError:
    DASHSCOPE_AVAILABLE = False

# 尝试导入OpenAI SDK
try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

# 加载环境变量（强制覆盖已有环境变量）
load_dotenv(override=True)

# 初始化Rich控制台
console = Console()


class Logger:
    """日志模块：记录系统运行过程"""

    def __init__(self, log_file: str = "data_analysis.log"):
        self.logger = logging.getLogger("CSVAnalyzer")
        self.logger.setLevel(logging.INFO)

        # 避免重复添加handler
        if not self.logger.handlers:
            # 文件处理器
            fh = logging.FileHandler(log_file, encoding='utf-8')
            fh.setLevel(logging.INFO)

            # 控制台处理器
            ch = logging.StreamHandler()
            ch.setLevel(logging.INFO)

            # 格式化器
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
            fh.setFormatter(formatter)
            ch.setFormatter(formatter)

            self.logger.addHandler(fh)
            self.logger.addHandler(ch)

    def info(self, message: str):
        self.logger.info(message)

    def error(self, message: str):
        self.logger.error(message)

    def warning(self, message: str):
        self.logger.warning(message)


class ConversationHistory:
    """对话历史管理类：存储和管理多轮对话的所有信息"""

    def __init__(self):
        self.csv_data: Optional[pd.DataFrame] = None
        self.questions: List[str] = []
        self.codes: List[str] = []
        self.results: List[str] = []
        self.explanations: List[str] = []
        self.errors: List[str] = []

    def set_data(self, data: pd.DataFrame):
        """设置CSV数据"""
        self.csv_data = data

    def add_question(self, question: str):
        """添加用户问题"""
        self.questions.append(question)

    def add_code(self, code: str):
        """添加生成的代码"""
        self.codes.append(code)

    def add_result(self, result: str):
        """添加执行结果"""
        self.results.append(result)

    def add_explanation(self, explanation: str):
        """添加大模型解释"""
        self.explanations.append(explanation)

    def add_error(self, error: str):
        """添加错误信息"""
        self.errors.append(error)

    def get_context(self) -> str:
        """获取完整的对话历史上下文"""
        context_parts = []

        for i in range(len(self.questions)):
            context_parts.append(f"\n=== 第 {i+1} 轮对话 ===")
            context_parts.append(f"问题: {self.questions[i]}")

            if i < len(self.codes):
                context_parts.append(f"生成的代码:\n{self.codes[i]}")

            if i < len(self.results):
                context_parts.append(f"执行结果:\n{self.results[i]}")

            if i < len(self.explanations):
                context_parts.append(f"解释: {self.explanations[i]}")

            if i < len(self.errors) and self.errors[i]:
                context_parts.append(f"错误信息: {self.errors[i]}")

        return "\n".join(context_parts)


class DataReader:
    """数据读取模块：读取和预处理CSV文件"""

    @staticmethod
    def load_csv(file_path: str) -> pd.DataFrame:
        """读取CSV文件并进行预处理"""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"文件不存在: {file_path}")

        # 读取CSV文件
        df = pd.read_csv(file_path)

        # 预处理Sales列：移除$和逗号，转换为浮点型
        if 'Sales' in df.columns:
            df['Sales'] = df['Sales'].astype(str).str.replace('$', '').str.replace(',', '').str.strip()
            df['Sales'] = pd.to_numeric(df['Sales'], errors='coerce')

        # 预处理Rating列：移除%，转换为浮点型
        if 'Rating' in df.columns:
            df['Rating'] = df['Rating'].astype(str).str.replace('%', '').str.strip()
            df['Rating'] = pd.to_numeric(df['Rating'], errors='coerce')

        # 检查Year列
        if 'Year' in df.columns:
            df['Year'] = pd.to_numeric(df['Year'], errors='coerce')

        return df


class LLMClient:
    """大模型调用模块：支持通义千问和OpenAI"""

    def __init__(self):
        # 优先使用通义千问
        dashscope_key = os.getenv("DASHSCOPE_API_KEY")

        if dashscope_key and dashscope_key != "your_dashscope_api_key_here":
            if not DASHSCOPE_AVAILABLE:
                raise ValueError("请先安装dashscope库: pip install dashscope")
            self.provider = "dashscope"
            self.api_key = dashscope_key
            self.model = os.getenv("QWEN_MODEL", "qwen-plus")
            dashscope.api_key = self.api_key
            console.print(f"[green]✓ 使用通义千问 ({self.model})[/green]")
        else:
            # 使用OpenAI
            openai_key = os.getenv("OPENAI_API_KEY")
            if not openai_key or openai_key == "your_openai_api_key_here":
                raise ValueError("请在.env文件中配置有效的API密钥（DASHSCOPE_API_KEY 或 OPENAI_API_KEY）")
            if not OPENAI_AVAILABLE:
                raise ValueError("请先安装openai库: pip install openai")
            self.provider = "openai"
            self.api_key = openai_key
            self.base_url = os.getenv("OPENAI_API_BASE", "https://api.openai.com/v1")
            self.model = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")
            self.client = OpenAI(api_key=self.api_key, base_url=self.base_url)
            console.print(f"[green]✓ 使用OpenAI ({self.model})[/green]")

    def _call_qwen(self, messages: list, max_tokens: int = 2000) -> str:
        """调用通义千问API"""
        try:
            response = dashscope.Generation.call(
                model=self.model,
                messages=messages,
                result_format='message',
                max_tokens=max_tokens,
                temperature=0.7
            )

            if response.status_code == 200:
                return response.output.choices[0]['message']['content']
            else:
                raise Exception(f"API调用失败: {response.code} - {response.message}")

        except Exception as e:
            raise Exception(f"通义千问调用失败: {str(e)}")

    def _call_openai(self, messages: list, max_tokens: int = 2000) -> str:
        """调用OpenAI API"""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.7,
                max_tokens=max_tokens
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            raise Exception(f"OpenAI调用失败: {str(e)}")

    def _call(self, messages: list, max_tokens: int = 2000) -> str:
        """统一的调用接口"""
        if self.provider == "dashscope":
            return self._call_qwen(messages, max_tokens)
        else:
            return self._call_openai(messages, max_tokens)

    def generate_code(self, question: str, history: ConversationHistory) -> str:
        """生成Python代码"""
        # 构建提示词
        data_info = ""
        if history.csv_data is not None:
            data_info = f"""
数据信息：
- 数据列名：{', '.join(history.csv_data.columns.tolist())}
- 数据行数：{len(history.csv_data)}
- 数据前5行：
{history.csv_data.head().to_string()}
"""

        history_context = history.get_context()

        prompt = f"""你是一个专业的Python数据分析专家。请根据用户的问题生成Python代码来分析CSV数据。

{data_info}

历史对话：
{history_context if history_context else "（暂无历史对话）"}

当前问题：{question}

要求：
1. 使用pandas库处理数据，数据已加载到变量df中
2. 如果需要绘图，使用matplotlib，并保存为PNG文件（使用英文文件名）
3. 代码应该完整且可以直接执行
4. 使用print()输出关键结果
5. 只返回代码，不要包含其他解释
6. 代码需要处理可能的异常情况

请生成Python代码："""

        messages = [
            {"role": "system", "content": "你是一个专业的Python数据分析代码生成助手。"},
            {"role": "user", "content": prompt}
        ]

        try:
            code = self._call(messages, max_tokens=2000)

            # 清理代码块标记
            code = code.replace('```python', '').replace('```', '').strip()

            return code

        except Exception as e:
            raise Exception(f"大模型调用失败: {str(e)}")

    def explain_result(self, question: str, code: str, result: str, history: ConversationHistory) -> str:
        """解释执行结果"""

        history_context = history.get_context()

        prompt = f"""你是一个数据分析专家。请基于代码执行结果，用自然语言回答用户的原始问题。

历史对话：
{history_context if history_context else "（暂无历史对话）"}

用户问题：{question}

生成的代码：
{code}

代码执行结果：
{result}

请用简洁、专业的语言解释分析结果，直接回答用户的问题："""

        messages = [
            {"role": "system", "content": "你是一个专业的数据分析解释助手。"},
            {"role": "user", "content": prompt}
        ]

        try:
            explanation = self._call(messages, max_tokens=1000)
            return explanation.strip()

        except Exception as e:
            raise Exception(f"大模型调用失败: {str(e)}")


class CodeExecutor:
    """代码执行模块：安全执行生成的Python代码"""

    @staticmethod
    def execute(code: str, df: pd.DataFrame, timeout: int = 30) -> tuple:
        """执行代码并返回结果和错误信息"""
        # 准备执行环境
        local_vars = {
            'df': df.copy(),
            'pd': pd,
            'plt': plt,
            'datetime': datetime
        }

        # 捕获标准输出
        old_stdout = sys.stdout
        sys.stdout = StringIO()

        try:
            # 执行代码
            exec(code, local_vars)

            # 获取输出
            output = sys.stdout.getvalue()

            # 如果没有输出但有变量，尝试打印主要结果
            if not output.strip():
                # 检查是否有result变量
                if 'result' in local_vars:
                    output = str(local_vars['result'])

            return output, None

        except Exception as e:
            # 捕获错误信息
            error_msg = f"{type(e).__name__}: {str(e)}\n\n{traceback.format_exc()}"
            return "", error_msg

        finally:
            # 恢复标准输出
            sys.stdout = old_stdout


class CodeCorrector:
    """代码纠错模块：自动修复执行错误的代码"""

    def __init__(self, llm_client: LLMClient, max_corrections: int = 3):
        self.llm_client = llm_client
        self.max_corrections = max_corrections

    def correct_code(self, code: str, error: str, question: str, history: ConversationHistory) -> tuple:
        """纠错代码，返回修正后的代码和是否成功"""
        for attempt in range(self.max_corrections):
            console.print(f"\n[yellow]第 {attempt + 1} 次尝试纠错...[/yellow]")

            # 构建纠错提示词
            history_context = history.get_context()

            prompt = f"""之前生成的代码执行时出现了错误，请分析错误原因并生成修正后的代码。

历史对话：
{history_context if history_context else "（暂无历史对话）"}

用户问题：{question}

原始代码：
{code}

错误信息：
{error}

请分析错误原因并生成修正后的完整代码。只返回代码，不要包含其他解释。"""

            messages = [
                {"role": "system", "content": "你是一个Python代码纠错专家。"},
                {"role": "user", "content": prompt}
            ]

            try:
                corrected_code = self.llm_client._call(messages, max_tokens=2000)
                corrected_code = corrected_code.replace('```python', '').replace('```', '').strip()

                # 尝试执行修正后的代码
                result, new_error = CodeExecutor.execute(corrected_code, history.csv_data)

                if new_error is None:
                    return corrected_code, result, None
                else:
                    error = new_error
                    code = corrected_code

            except Exception as e:
                error = str(e)

        # 达到最大纠错次数仍未成功
        return code, "", f"经过 {self.max_corrections} 次纠错仍无法成功执行代码。最后错误：{error}"


class CSVAnalyzerSystem:
    """CSV数据分析系统主类"""

    def __init__(self):
        self.logger = Logger()
        self.history = ConversationHistory()
        self.llm_client = None
        self.corrector = None

    def initialize(self):
        """初始化系统"""
        console.print(Panel.fit(
            "[bold blue]大模型CSV数据分析系统[/bold blue]\n"
            "基于Code Interpreter思想（支持通义千问和OpenAI）",
            border_style="blue"
        ))

        # 初始化大模型客户端
        try:
            self.llm_client = LLMClient()
            self.corrector = CodeCorrector(
                self.llm_client,
                max_corrections=int(os.getenv("MAX_ERROR_CORRECTIONS", 3))
            )
        except Exception as e:
            console.print(f"[red]✗ 大模型客户端初始化失败: {str(e)}[/red]")
            console.print("[yellow]请检查.env文件中的API配置（DASHSCOPE_API_KEY 或 OPENAI_API_KEY）[/yellow]")
            sys.exit(1)

        # 加载CSV数据
        csv_path = console.input("\n[bold cyan]请输入CSV文件路径:[/bold cyan] ").strip()

        try:
            df = DataReader.load_csv(csv_path)
            self.history.set_data(df)
            self.logger.info(f"成功加载CSV文件: {csv_path}")
            console.print(f"[green]✓ 成功加载数据，共 {len(df)} 行[/green]")

            # 显示数据预览
            console.print("\n[bold]数据预览：[/bold]")
            console.print(df.head().to_string())

        except Exception as e:
            self.logger.error(f"加载CSV文件失败: {str(e)}")
            console.print(f"[red]✗ 加载CSV文件失败: {str(e)}[/red]")
            sys.exit(1)

    def run(self):
        """运行主循环"""
        console.print("\n[bold green]系统就绪！请输入您的数据分析问题（输入 'exit' 退出）[/bold green]\n")

        while True:
            # 获取用户问题
            question = console.input("\n[bold cyan]请输入分析问题:[/bold cyan] ").strip()

            if question.lower() == 'exit':
                console.print("\n[yellow]感谢使用，再见！[/yellow]")
                break

            if not question:
                continue

            try:
                self.process_question(question)
            except KeyboardInterrupt:
                console.print("\n[yellow]用户中断操作[/yellow]")
                break
            except Exception as e:
                self.logger.error(f"处理问题时发生错误: {str(e)}")
                console.print(f"[red]处理问题时发生错误: {str(e)}[/red]")

    def process_question(self, question: str):
        """处理单个问题"""
        self.logger.info(f"收到问题: {question}")

        # 添加问题到历史
        self.history.add_question(question)

        # 生成代码
        console.print("\n[bold]1. 正在生成Python代码...[/bold]")
        code = self.llm_client.generate_code(question, self.history)
        self.history.add_code(code)

        # 显示生成的代码
        console.print("\n[bold yellow]生成的代码：[/bold yellow]")
        syntax = Syntax(code, "python", theme="monokai", line_numbers=True)
        console.print(syntax)

        # 执行代码
        console.print("\n[bold]2. 正在执行代码...[/bold]")
        result, error = CodeExecutor.execute(code, self.history.csv_data)

        # 如果执行失败，尝试纠错
        if error:
            self.history.add_error(error)
            console.print(f"\n[red]代码执行失败: {error[:200]}...[/red]")

            # 自动纠错
            corrected_code, result, correction_error = self.corrector.correct_code(
                code, error, question, self.history
            )

            if correction_error:
                console.print(f"[red]✗ {correction_error}[/red]")
                self.history.add_result("")
                self.history.add_explanation(f"代码执行失败：{correction_error}")
                return
            else:
                console.print("[green]✓ 代码纠错成功[/green]")
                self.history.codes[-1] = corrected_code  # 更新为修正后的代码
                self.history.errors[-1] = ""  # 清空错误

        # 显示执行结果
        self.history.add_result(result)
        console.print("\n[bold green]执行结果：[/bold green]")
        console.print(Panel(result if result else "（无输出）", border_style="green"))

        # 解释结果
        console.print("\n[bold]3. 正在生成分析解释...[/bold]")
        explanation = self.llm_client.explain_result(
            question,
            self.history.codes[-1],
            result,
            self.history
        )
        self.history.add_explanation(explanation)

        # 显示解释
        console.print("\n[bold magenta]分析解释：[/bold magenta]")
        console.print(Panel(explanation, border_style="magenta"))

        self.logger.info(f"问题处理完成: {question}")


def main():
    """主函数"""
    try:
        system = CSVAnalyzerSystem()
        system.initialize()
        system.run()
    except KeyboardInterrupt:
        console.print("\n[yellow]程序被用户中断[/yellow]")
        sys.exit(0)
    except Exception as e:
        console.print(f"\n[red]系统错误: {str(e)}[/red]")
        sys.exit(1)


if __name__ == "__main__":
    main()
