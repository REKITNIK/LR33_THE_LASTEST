#!/usr/bin/env python3
"""
Анализ реального покрытия кода из gcovr/lcov
"""

import json
import os
import subprocess
import sys
from datetime import datetime

def analyze_gcovr_coverage():
    """Анализирует покрытие из gcovr JSON"""
    json_file = "coverage/coverage.json"
    
    if not os.path.exists(json_file):
        print("❌ No coverage data found!")
        return None
    
    with open(json_file, 'r') as f:
        data = json.load(f)
    
    coverage_data = []
    totals = {
        'lines': {'covered': 0, 'total': 0},
        'functions': {'covered': 0, 'total': 0},
        'branches': {'covered': 0, 'total': 0}
    }
    
    for file_data in data['files']:
        filename = os.path.basename(file_data['file'])
        
        # Пропускаем не наши файлы
        if not filename.endswith('.h'):
            continue
            
        line_coverage = file_data['line_covered'] / file_data['line_total'] * 100 if file_data['line_total'] > 0 else 0
        function_coverage = file_data['function_covered'] / file_data['function_total'] * 100 if file_data['function_total'] > 0 else 0
        branch_coverage = file_data['branch_covered'] / file_data['branch_total'] * 100 if file_data['branch_total'] > 0 else 0
        
        coverage_data.append({
            'filename': filename,
            'lines': {
                'covered': file_data['line_covered'],
                'total': file_data['line_total'],
                'percent': line_coverage
            },
            'functions': {
                'covered': file_data['function_covered'],
                'total': file_data['function_total'],
                'percent': function_coverage
            },
            'branches': {
                'covered': file_data['branch_covered'],
                'total': file_data['branch_total'],
                'percent': branch_coverage
            }
        })
        
        # Суммируем
        totals['lines']['covered'] += file_data['line_covered']
        totals['lines']['total'] += file_data['line_total']
        totals['functions']['covered'] += file_data['function_covered']
        totals['functions']['total'] += file_data['function_total']
        totals['branches']['covered'] += file_data['branch_covered']
        totals['branches']['total'] += file_data['branch_total']
    
    # Рассчитываем проценты
    for key in totals:
        if totals[key]['total'] > 0:
            totals[key]['percent'] = totals[key]['covered'] / totals[key]['total'] * 100
        else:
            totals[key]['percent'] = 0
    
    return coverage_data, totals

def generate_real_html_report(coverage_data, totals):
    """Генерирует HTML отчет из реальных данных"""
    
    def get_color_class(percent):
        if percent >= 90:
            return 'green'
        elif percent >= 75:
            return 'yellow'
        else:
            return 'red'
    
    def format_percentage(data):
        return f" {data['percent']:6.2f}% ({data['covered']}/{data['total']})"
    
    # Генерируем строки таблицы
    table_rows = []
    for item in coverage_data:
        table_rows.append(f"""
        <tr class='light-row'>
            <td><pre><a href='{item["filename"]}.html'>{item["filename"]}</a></pre></td>
            <td class='column-entry-{get_color_class(item["functions"]["percent"])}'><pre>{format_percentage(item["functions"])}</pre></td>
            <td class='column-entry-{get_color_class(item["lines"]["percent"])}'><pre>{format_percentage(item["lines"])}</pre></td>
            <td class='column-entry-{get_color_class(item["lines"]["percent"])}'><pre>{format_percentage(item["lines"])}</pre></td>
            <td class='column-entry-{get_color_class(item["branches"]["percent"])}'><pre>{format_percentage(item["branches"])}</pre></td>
        </tr>
        """)
    
    # Строка итогов
    totals_row = f"""
    <tr class='light-row-bold'>
        <td><pre>Totals</pre></td>
        <td class='column-entry-{get_color_class(totals["functions"]["percent"])}'><pre>{format_percentage(totals["functions"])}</pre></td>
        <td class='column-entry-{get_color_class(totals["lines"]["percent"])}'><pre>{format_percentage(totals["lines"])}</pre></td>
        <td class='column-entry-{get_color_class(totals["lines"]["percent"])}'><pre>{format_percentage(totals["lines"])}</pre></td>
        <td class='column-entry-{get_color_class(totals["branches"]["percent"])}'><pre>{format_percentage(totals["branches"])}</pre></td>
    </tr>
    """
    
    html = f"""<!doctype html>
<html>
<head>
<meta name='viewport' content='width=device-width,initial-scale=1'>
<meta charset='UTF-8'>
<style>
    body {{ font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }}
    h2, h4, h5 {{ color: #333; margin: 10px 0; }}
    .centered {{ text-align: center; }}
    table {{ width: 100%; border-collapse: collapse; background: white; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }}
    th, td {{ padding: 12px 15px; text-align: left; border-bottom: 1px solid #ddd; }}
    th {{ background: #4CAF50; color: white; font-weight: bold; }}
    tr:hover {{ background: #f5f5f5; }}
    .light-row {{ background: #fafafa; }}
    .light-row-bold {{ background: #e9ecef; font-weight: bold; }}
    .column-entry-green {{ color: #4CAF50; font-weight: bold; }}
    .column-entry-yellow {{ color: #FFC107; font-weight: bold; }}
    .column-entry-red {{ color: #F44336; font-weight: bold; }}
    pre {{ margin: 0; font-family: 'Courier New', monospace; }}
    a {{ color: #2196F3; text-decoration: none; }}
    a:hover {{ text-decoration: underline; }}
</style>
</head>
<body>
<h2>Real Coverage Report</h2>
<h4>Created: {datetime.now().strftime("%Y-%m-%d %H:%M")}</h4>
<p>This report shows <strong>real code coverage data</strong> collected from test execution.</p>
<div class='centered'>
<table>
<tr>
    <td>Filename</td>
    <td>Function Coverage</td>
    <td>Line Coverage</td>
    <td>Region Coverage</td>
    <td>Branch Coverage</td>
</tr>
{"".join(table_rows)}
{totals_row}
</table>
</div>
<h5>Generated from actual test execution data</h5>
</body>
</html>"""
    
    with open('coverage/real_report.html', 'w') as f:
        f.write(html)
    
    return 'coverage/real_report.html'

def main():
    print("📊 Analyzing real coverage data...")
    
    # Пытаемся получить реальные данные
    coverage_data, totals = analyze_gcovr_coverage()
    
    if not coverage_data:
        print("❌ No real coverage data available!")
        print("\nTo get real coverage data:")
        print("1. Rebuild with coverage: cmake -DENABLE_COVERAGE=ON ..")
        print("2. Run: make real_coverage")
        print("3. Or manually: ./tests_gtest && gcovr --html-details coverage/index.html")
        return
    
    # Генерируем отчет
    report_file = generate_real_html_report(coverage_data, totals)
    
    print("\n📈 Real Coverage Summary:")
    print("=" * 80)
    print(f"{'Filename':20} {'Functions':12} {'Lines':12} {'Branches':12}")
    print("-" * 80)
    
    for item in coverage_data:
        print(f"{item['filename']:20} "
              f"{item['functions']['percent']:6.1f}% "
              f"{item['lines']['percent']:6.1f}% "
              f"{item['branches']['percent']:6.1f}%")
    
    print("-" * 80)
    print(f"{'TOTALS':20} "
          f"{totals['functions']['percent']:6.1f}% "
          f"{totals['lines']['percent']:6.1f}% "
          f"{totals['branches']['percent']:6.1f}%")
    
    print(f"\n✅ Real report generated: {report_file}")
    print("📊 This is ACTUAL coverage data from your tests!")

if __name__ == "__main__":
    main()
