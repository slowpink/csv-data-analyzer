#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
演示脚本：展示CSV数据分析系统的基本功能
（无需OpenAI API Key）
"""

import pandas as pd
import matplotlib.pyplot as plt
from rich.console import Console
from rich.panel import Panel
from rich.syntax import Syntax

console = Console()

def demo_data_loading():
    """演示数据加载和预处理"""
    console.print(Panel.fit(
        "[bold blue]演示1：数据加载与预处理[/bold blue]",
        border_style="blue"
    ))

    # 读取CSV
    df = pd.read_csv("大模型实习项目测试.csv")

    # 预处理
    df['Sales'] = df['Sales'].astype(str).str.replace('$', '').str.replace(',', '').str.strip()
    df['Sales'] = pd.to_numeric(df['Sales'], errors='coerce')

    df['Rating'] = df['Rating'].astype(str).str.replace('%', '').str.strip()
    df['Rating'] = pd.to_numeric(df['Rating'], errors='coerce')

    console.print(f"\n[green]✓ 成功加载数据，共 {len(df)} 行[/green]")
    console.print("\n[bold]数据预览：[/bold]")
    console.print(df.head(10).to_string())

    console.print("\n[bold]数据统计：[/bold]")
    console.print(f"年份范围: {df['Year'].min()} - {df['Year'].max()}")
    console.print(f"产品类别: {', '.join(df['Category'].unique())}")
    console.print(f"总销售额: ${df['Sales'].sum():,.2f}")

    return df

def demo_question_1(df):
    """演示问题1：Clothing销售额趋势分析"""
    console.print("\n" + "="*80)
    console.print(Panel.fit(
        "[bold blue]演示2：问题1 - 分析Clothing随时间变化的总销售额趋势[/bold blue]",
        border_style="blue"
    ))

    # 模拟生成的代码
    code = """# 筛选Clothing类别的数据
clothing_data = df[df['Category'] == 'Clothing']

# 按年份分组并计算总销售额
sales_by_year = clothing_data.groupby('Year')['Sales'].sum().reset_index()
sales_by_year = sales_by_year.sort_values('Year')

print("Clothing类别按年份的总销售额:")
print(sales_by_year)

# 绘制趋势图
import matplotlib.pyplot as plt

plt.figure(figsize=(10, 6))
plt.plot(sales_by_year['Year'], sales_by_year['Sales'], marker='o', linewidth=2)
plt.xlabel('Year')
plt.ylabel('Total Sales ($)')
plt.title('Clothing Sales Trend Over Time')
plt.grid(True, alpha=0.3)
plt.savefig('clothing_sales_trend.png', dpi=300, bbox_inches='tight')
print("\\n图表已保存为: clothing_sales_trend.png")
"""

    console.print("\n[bold yellow]生成的Python代码：[/bold yellow]")
    syntax = Syntax(code, "python", theme="monokai", line_numbers=True)
    console.print(syntax)

    # 执行代码
    console.print("\n[bold]2. 正在执行代码...[/bold]")
    clothing_data = df[df['Category'] == 'Clothing']
    sales_by_year = clothing_data.groupby('Year')['Sales'].sum().reset_index()
    sales_by_year = sales_by_year.sort_values('Year')

    # 绘图
    plt.figure(figsize=(10, 6))
    plt.plot(sales_by_year['Year'], sales_by_year['Sales'], marker='o', linewidth=2, color='#2E86AB')
    plt.xlabel('Year', fontsize=12)
    plt.ylabel('Total Sales ($)', fontsize=12)
    plt.title('Clothing Sales Trend Over Time', fontsize=14, fontweight='bold')
    plt.grid(True, alpha=0.3)
    plt.savefig('clothing_sales_trend.png', dpi=300, bbox_inches='tight')
    plt.close()

    result = f"Clothing类别按年份的总销售额:\n{sales_by_year.to_string(index=False)}\n\n图表已保存为: clothing_sales_trend.png"

    console.print("\n[bold green]执行结果：[/bold green]")
    console.print(Panel(result, border_style="green"))

    # 模拟解释
    explanation = f"""根据数据分析结果，Clothing类别的销售额呈现以下趋势：

1. **2015年**：总销售额为 ${sales_by_year[sales_by_year['Year']==2015]['Sales'].values[0]:,.2f}
2. **2016年**：总销售额为 ${sales_by_year[sales_by_year['Year']==2016]['Sales'].values[0]:,.2f}
3. **2017年**：总销售额为 ${sales_by_year[sales_by_year['Year']==2017]['Sales'].values[0]:,.2f}

从2015年到2017年，Clothing类别的销售额整体呈现上升趋势，其中2016年增长最为显著。
趋势图已保存为 clothing_sales_trend.png，可以直观地看到销售额的变化趋势。"""

    console.print("\n[bold magenta]分析解释：[/bold magenta]")
    console.print(Panel(explanation, border_style="magenta"))

    return sales_by_year

def demo_question_2(df):
    """演示问题2：Bikes销售额趋势分析"""
    console.print("\n" + "="*80)
    console.print(Panel.fit(
        "[bold blue]演示3：问题2 - 对Bikes进行同样的销售额趋势分析[/bold blue]",
        border_style="blue"
    ))

    code = """# 筛选Bikes类别的数据（基于前序问题的分析模式）
bikes_data = df[df['Category'] == 'Bikes']

# 按年份分组并计算总销售额
sales_by_year = bikes_data.groupby('Year')['Sales'].sum().reset_index()
sales_by_year = sales_by_year.sort_values('Year')

print("Bikes类别按年份的总销售额:")
print(sales_by_year)

# 绘制趋势图
import matplotlib.pyplot as plt

plt.figure(figsize=(10, 6))
plt.plot(sales_by_year['Year'], sales_by_year['Sales'], marker='s', linewidth=2, color='orange')
plt.xlabel('Year')
plt.ylabel('Total Sales ($)')
plt.title('Bikes Sales Trend Over Time')
plt.grid(True, alpha=0.3)
plt.savefig('bikes_sales_trend.png', dpi=300, bbox_inches='tight')
print("\\n图表已保存为: bikes_sales_trend.png")
"""

    console.print("\n[bold yellow]生成的Python代码：[/bold yellow]")
    syntax = Syntax(code, "python", theme="monokai", line_numbers=True)
    console.print(syntax)

    # 执行
    console.print("\n[bold]2. 正在执行代码...[/bold]")
    bikes_data = df[df['Category'] == 'Bikes']
    sales_by_year = bikes_data.groupby('Year')['Sales'].sum().reset_index()
    sales_by_year = sales_by_year.sort_values('Year')

    plt.figure(figsize=(10, 6))
    plt.plot(sales_by_year['Year'], sales_by_year['Sales'], marker='s', linewidth=2, color='orange')
    plt.xlabel('Year', fontsize=12)
    plt.ylabel('Total Sales ($)', fontsize=12)
    plt.title('Bikes Sales Trend Over Time', fontsize=14, fontweight='bold')
    plt.grid(True, alpha=0.3)
    plt.savefig('bikes_sales_trend.png', dpi=300, bbox_inches='tight')
    plt.close()

    result = f"Bikes类别按年份的总销售额:\n{sales_by_year.to_string(index=False)}\n\n图表已保存为: bikes_sales_trend.png"

    console.print("\n[bold green]执行结果：[/bold green]")
    console.print(Panel(result, border_style="green"))

    explanation = f"""基于前序Clothing分析的模式，对Bikes类别的销售额趋势分析如下：

1. **2015年**：总销售额为 ${sales_by_year[sales_by_year['Year']==2015]['Sales'].values[0]:,.2f}
2. **2016年**：总销售额为 ${sales_by_year[sales_by_year['Year']==2016]['Sales'].values[0]:,.2f}
3. **2017年**：总销售额为 ${sales_by_year[sales_by_year['Year']==2017]['Sales'].values[0]:,.2f}

Bikes类别的销售额同样呈现上升趋势，特别是2017年有显著增长。
这可能与市场需求增加或新产品线推出有关。
趋势图已保存为 bikes_sales_trend.png。"""

    console.print("\n[bold magenta]分析解释：[/bold magenta]")
    console.print(Panel(explanation, border_style="magenta"))

    return sales_by_year

def demo_question_3(df):
    """演示问题3：Components与Accessories对比"""
    console.print("\n" + "="*80)
    console.print(Panel.fit(
        "[bold blue]演示4：问题3 - 哪些年份Components比Accessories的总销售额高？[/bold blue]",
        border_style="blue"
    ))

    code = """# 按年份分组计算Components和Accessories的总销售额
components_sales = df[df['Category'] == 'Components'].groupby('Year')['Sales'].sum()
accessories_sales = df[df['Category'] == 'Accessories'].groupby('Year')['Sales'].sum()

# 合并数据进行对比
comparison = pd.DataFrame({
    'Year': components_sales.index,
    'Components': components_sales.values,
    'Accessories': accessories_sales.values
})

# 找出Components销售额高于Accessories的年份
comparison['Difference'] = comparison['Components'] - comparison['Accessories']
higher_years = comparison[comparison['Difference'] > 0]

print("年度销售额对比:")
print(comparison)
print("\\nComponents销售额高于Accessories的年份:")
if len(higher_years) > 0:
    print(higher_years[['Year', 'Components', 'Accessories', 'Difference']])
else:
    print("没有年份Components的销售额高于Accessories")
"""

    console.print("\n[bold yellow]生成的Python代码：[/bold yellow]")
    syntax = Syntax(code, "python", theme="monokai", line_numbers=True)
    console.print(syntax)

    # 执行
    console.print("\n[bold]2. 正在执行代码...[/bold]")
    components_sales = df[df['Category'] == 'Components'].groupby('Year')['Sales'].sum()
    accessories_sales = df[df['Category'] == 'Accessories'].groupby('Year')['Sales'].sum()

    comparison = pd.DataFrame({
        'Year': components_sales.index,
        'Components': components_sales.values,
        'Accessories': accessories_sales.values
    })

    comparison['Difference'] = comparison['Components'] - comparison['Accessories']
    higher_years = comparison[comparison['Difference'] > 0]

    result = f"年度销售额对比:\n{comparison.to_string(index=False)}\n\nComponents销售额高于Accessories的年份:\n"
    if len(higher_years) > 0:
        result += higher_years[['Year', 'Components', 'Accessories', 'Difference']].to_string(index=False)
    else:
        result += "没有年份Components的销售额高于Accessories"

    console.print("\n[bold green]执行结果：[/bold green]")
    console.print(Panel(result, border_style="green"))

    if len(higher_years) > 0:
        years_list = higher_years['Year'].tolist()
        explanation = f"""根据对比分析，在以下年份中Components的总销售额高于Accessories：

{', '.join(map(str, years_list))}

具体对比数据：
{higher_years[['Year', 'Components', 'Accessories', 'Difference']].to_string(index=False)}

在这些年份中，Components类别的市场表现优于Accessories类别。"""
    else:
        explanation = """根据对比分析，在所有年份（2015-2017）中，Accessories类别的总销售额均高于Components类别。

这表明Accessories产品线在整个时间范围内都有更强的市场需求。建议关注Accessories类别的成功因素，并探索如何提升Components类别的销售表现。"""

    console.print("\n[bold magenta]分析解释：[/bold magenta]")
    console.print(Panel(explanation, border_style="magenta"))

def main():
    """主演示流程"""
    console.print("\n" + "="*80)
    console.print(Panel.fit(
        "[bold cyan]大模型CSV数据分析系统 - 演示模式[/bold cyan]\n"
        "本演示展示系统的核心功能（无需API Key）",
        border_style="cyan"
    ))
    console.print("="*80 + "\n")

    # 演示数据加载
    df = demo_data_loading()

    # 演示三个关联问题
    demo_question_1(df)
    demo_question_2(df)
    demo_question_3(df)

    # 结束
    console.print("\n" + "="*80)
    console.print(Panel.fit(
        "[bold green]演示完成！[/bold green]\n\n"
        "要使用完整功能（需要OpenAI API Key）：\n"
        "1. 复制 .env.example 为 .env\n"
        "2. 填入您的 OPENAI_API_KEY\n"
        "3. 运行: python main.py",
        border_style="green"
    ))
    console.print("="*80 + "\n")

if __name__ == "__main__":
    main()
