#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试通义千问API连接
"""

import os
from dotenv import load_dotenv
from rich.console import Console

load_dotenv()
console = Console()

try:
    import dashscope
    DASHSCOPE_AVAILABLE = True
except ImportError:
    DASHSCOPE_AVAILABLE = False

def test_qwen():
    """测试通义千问API"""
    console.print("[bold]测试通义千问API连接...[/bold]")

    if not DASHSCOPE_AVAILABLE:
        console.print("[red]✗ dashscope SDK未安装，请运行: pip install dashscope[/red]")
        return False

    dashscope_key = os.getenv("DASHSCOPE_API_KEY")
    if not dashscope_key or dashscope_key == "your_dashscope_api_key_here":
        console.print("[red]✗ 请在.env文件中配置有效的DASHSCOPE_API_KEY[/red]")
        return False

    dashscope.api_key = dashscope_key
    model = os.getenv("QWEN_MODEL", "qwen-plus")

    console.print(f"[green]✓ 配置文件已加载[/green]")
    console.print(f"  模型: {model}")
    console.print(f"  API Key: {dashscope_key[:20]}...{dashscope_key[-10:]}")

    try:
        response = dashscope.Generation.call(
            model=model,
            messages=[
                {"role": "system", "content": "你是一个Python数据分析专家。"},
                {"role": "user", "content": "请简单介绍一下你自己，用一句话回答。"}
            ],
            result_format='message',
            max_tokens=100
        )

        if response.status_code == 200:
            answer = response.output.choices[0]['message']['content']
            console.print("\n[bold green]✓ API调用成功！[/bold green]")
            console.print(f"模型回答: {answer}")
            return True
        else:
            console.print(f"\n[red]✗ API调用失败[/red]")
            console.print(f"错误码: {response.code}")
            console.print(f"错误信息: {response.message}")
            return False

    except Exception as e:
        console.print(f"\n[red]✗ 发生错误: {str(e)}[/red]")
        return False

if __name__ == "__main__":
    success = test_qwen()
    if success:
        console.print("\n[bold green]通义千问配置正确，可以运行 python main.py 开始使用！[/bold green]")
    else:
        console.print("\n[bold yellow]请检查配置后重试[/bold yellow]")
