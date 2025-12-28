#!/usr/bin/env python3
"""
Google Test Coverage Report Generator
Calculates test coverage percentage by test suite and overall
"""

import xml.etree.ElementTree as ET
import html
import datetime
import json
import sys
import os

class TestCoverageAnalyzer:
    def __init__(self):
        self.total_tests = 0
        self.passed_tests = 0
        self.failed_tests = 0
        self.suites = []
        self.coverage_data = {}
        
    def analyze_xml(self, xml_file):
        """Анализирует XML отчет Google Test"""
        try:
            tree = ET.parse(xml_file)
            root = tree.getroot()
        except Exception as e:
            print(f"Error parsing XML: {e}")
            return False
        
        # Общая статистика
        self.total_tests = int(root.attrib.get('tests', 0))
        failures = int(root.attrib.get('failures', 0))
        errors = int(root.attrib.get('errors', 0))
        self.failed_tests = failures + errors
        self.passed_tests = self.total_tests - self.failed_tests
        
        # Анализ по тест-сьютам
        self.suites = []
        for testsuite in root.findall('testsuite'):
            suite_name = testsuite.attrib.get('name', 'Unknown')
            suite_tests = int(testsuite.attrib.get('tests', 0))
            suite_failures = int(testsuite.attrib.get('failures', 0))
            suite_errors = int(testsuite.attrib.get('errors', 0))
            suite_time = float(testsuite.attrib.get('time', 0))
            
            suite_passed = suite_tests - suite_failures - suite_errors
            coverage_percent = (suite_passed / suite_tests * 100) if suite_tests > 0 else 0
            
            # Собираем тесты
            tests = []
            for testcase in testsuite.findall('testcase'):
                test_name = testcase.attrib.get('name', 'Unknown')
                test_time = float(testcase.attrib.get('time', 0))
                test_passed = testcase.find('failure') is None and testcase.find('error') is None
                
                tests.append({
                    'name': test_name,
                    'time': test_time,
                    'passed': test_passed,
                    'failure': testcase.find('failure')
                })
            
            self.suites.append({
                'name': suite_name,
                'total_tests': suite_tests,
                'passed_tests': suite_passed,
                'failed_tests': suite_failures + suite_errors,
                'coverage': coverage_percent,
                'time': suite_time,
                'tests': tests
            })
        
        # Рассчитываем общее покрытие
        self.overall_coverage = (self.passed_tests / self.total_tests * 100) if self.total_tests > 0 else 0
        
        # Группируем по категориям (по первой части имени теста)
        self.analyze_categories()
        
        return True
    
    def analyze_categories(self):
        """Группирует тесты по категориям для лучшей визуализации"""
        categories = {}
        
        for suite in self.suites:
            # Извлекаем категорию из имени сьюта (например, "ArrayTest" -> "Array")
            category = suite['name'].replace('Test', '').replace('TEST', '')
            
            if category not in categories:
                categories[category] = {
                    'total': 0,
                    'passed': 0,
                    'suites': []
                }
            
            categories[category]['total'] += suite['total_tests']
            categories[category]['passed'] += suite['passed_tests']
            categories[category]['suites'].append(suite['name'])
        
        # Рассчитываем покрытие по категориям
        for category, data in categories.items():
            data['coverage'] = (data['passed'] / data['total'] * 100) if data['total'] > 0 else 0
        
        self.categories = categories
    
    def generate_html_report(self, html_file):
        """Генерирует HTML отчет с покрытием"""
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        html_content = f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Test Coverage Report</title>
    <style>
        :root {{
            --primary-color: #4CAF50;
            --secondary-color: #2196F3;
            --danger-color: #f44336;
            --warning-color: #FF9800;
            --dark-color: #333;
            --light-color: #f8f9fa;
            --border-color: #dee2e6;
        }}
        
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            line-height: 1.6;
            color: var(--dark-color);
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
        }}
        
        .container {{
            max-width: 1400px;
            margin: 0 auto;
            padding: 20px;
        }}
        
        .header {{
            text-align: center;
            margin-bottom: 30px;
            color: white;
            padding: 30px;
            border-radius: 15px;
            background: rgba(255, 255, 255, 0.1);
            backdrop-filter: blur(10px);
        }}
        
        .header h1 {{
            font-size: 2.8em;
            margin-bottom: 10px;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        }}
        
        .header .subtitle {{
            font-size: 1.2em;
            opacity: 0.9;
        }}
        
        .overall-coverage {{
            display: flex;
            justify-content: center;
            align-items: center;
            gap: 40px;
            margin-top: 30px;
            flex-wrap: wrap;
        }}
        
        .coverage-card {{
            background: white;
            border-radius: 15px;
            padding: 25px;
            text-align: center;
            min-width: 250px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
            transition: transform 0.3s;
        }}
        
        .coverage-card:hover {{
            transform: translateY(-5px);
        }}
        
        .coverage-percentage {{
            font-size: 3.5em;
            font-weight: bold;
            margin: 15px 0;
        }}
        
        .coverage-100 {{ color: #4CAF50; }}
        .coverage-90 {{ color: #8BC34A; }}
        .coverage-80 {{ color: #CDDC39; }}
        .coverage-70 {{ color: #FFC107; }}
        .coverage-60 {{ color: #FF9800; }}
        .coverage-below {{ color: #f44336; }}
        
        .progress-bar {{
            height: 20px;
            background: #e0e0e0;
            border-radius: 10px;
            overflow: hidden;
            margin: 20px 0;
        }}
        
        .progress-fill {{
            height: 100%;
            background: linear-gradient(90deg, var(--primary-color), var(--secondary-color));
            transition: width 1s ease-in-out;
        }}
        
        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin: 30px 0;
        }}
        
        .stat-item {{
            background: white;
            padding: 20px;
            border-radius: 10px;
            text-align: center;
            box-shadow: 0 5px 15px rgba(0,0,0,0.1);
        }}
        
        .stat-number {{
            font-size: 2em;
            font-weight: bold;
            display: block;
            margin: 10px 0;
        }}
        
        .stat-total {{ color: var(--secondary-color); }}
        .stat-passed {{ color: var(--primary-color); }}
        .stat-failed {{ color: var(--danger-color); }}
        
        .section {{
            background: white;
            border-radius: 15px;
            padding: 25px;
            margin-bottom: 30px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.1);
        }}
        
        .section-title {{
            font-size: 1.8em;
            margin-bottom: 20px;
            color: var(--dark-color);
            border-bottom: 3px solid var(--primary-color);
            padding-bottom: 10px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }}
        
        .category-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
            margin-top: 20px;
        }}
        
        .category-card {{
            background: var(--light-color);
            border-radius: 10px;
            padding: 20px;
            border-left: 5px solid var(--primary-color);
        }}
        
        .category-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 15px;
        }}
        
        .suite-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(350px, 1fr));
            gap: 15px;
        }}
        
        .suite-card {{
            background: var(--light-color);
            border-radius: 8px;
            padding: 15px;
            margin-bottom: 10px;
            border: 1px solid var(--border-color);
        }}
        
        .suite-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            cursor: pointer;
            padding: 10px;
            background: white;
            border-radius: 5px;
            margin-bottom: 10px;
        }}
        
        .suite-tests {{
            display: none;
            padding: 10px;
            background: white;
            border-radius: 5px;
        }}
        
        .test-item {{
            padding: 8px;
            margin: 5px 0;
            border-radius: 4px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }}
        
        .test-passed {{ background: #d4edda; color: #155724; }}
        .test-failed {{ background: #f8d7da; color: #721c24; }}
        
        .test-status {{
            padding: 3px 8px;
            border-radius: 3px;
            font-size: 0.8em;
            font-weight: bold;
        }}
        
        .status-passed {{ background: #4CAF50; color: white; }}
        .status-failed {{ background: #f44336; color: white; }}
        
        .failure-details {{
            background: #fff5f5;
            border-left: 3px solid #f44336;
            padding: 10px;
            margin-top: 5px;
            font-family: monospace;
            white-space: pre-wrap;
            font-size: 0.9em;
            display: none;
        }}
        
        .coverage-badge {{
            display: inline-block;
            padding: 5px 15px;
            border-radius: 20px;
            font-weight: bold;
            font-size: 0.9em;
        }}
        
        .badge-excellent {{ background: #4CAF50; color: white; }}
        .badge-good {{ background: #8BC34A; color: white; }}
        .badge-fair {{ background: #FFC107; color: black; }}
        .badge-poor {{ background: #FF9800; color: white; }}
        .badge-bad {{ background: #f44336; color: white; }}
        
        .footer {{
            text-align: center;
            padding: 20px;
            color: white;
            margin-top: 40px;
            font-size: 0.9em;
            opacity: 0.8;
        }}
        
        .timestamp {{
            color: #666;
            font-size: 0.9em;
            margin-top: 10px;
        }}
        
        .controls {{
            display: flex;
            gap: 10px;
            margin-bottom: 20px;
            flex-wrap: wrap;
        }}
        
        .btn {{
            padding: 8px 15px;
            border: none;
            border-radius: 5px;
            cursor: pointer;
            font-weight: bold;
            transition: all 0.3s;
        }}
        
        .btn-primary {{ background: var(--primary-color); color: white; }}
        .btn-secondary {{ background: var(--secondary-color); color: white; }}
        .btn-warning {{ background: var(--warning-color); color: white; }}
        
        .btn:hover {{ opacity: 0.9; transform: translateY(-2px); }}
        
        @media (max-width: 768px) {{
            .container {{ padding: 10px; }}
            .header h1 {{ font-size: 2em; }}
            .overall-coverage {{ flex-direction: column; }}
            .coverage-card {{ min-width: 100%; }}
            .category-grid, .suite-grid {{ grid-template-columns: 1fr; }}
        }}
        
        /* Анимации */
        @keyframes fadeIn {{
            from {{ opacity: 0; transform: translateY(20px); }}
            to {{ opacity: 1; transform: translateY(0); }}
        }}
        
        .fade-in {{
            animation: fadeIn 0.5s ease-out;
        }}
    </style>
    <script>
        document.addEventListener('DOMContentLoaded', function() {{
            // Инициализация прогресс-баров
            document.querySelectorAll('.progress-fill').forEach(bar => {{
                const width = bar.style.width;
                bar.style.width = '0';
                setTimeout(() => {{
                    bar.style.width = width;
                }}, 100);
            }});
            
            // Добавление анимации
            document.querySelectorAll('.section, .coverage-card').forEach(el => {{
                el.classList.add('fade-in');
            }});
        }});
        
        function toggleSuite(suiteId) {{
            const content = document.getElementById(`suite-tests-${{suiteId}}`);
            const icon = document.getElementById(`suite-icon-${{suiteId}}`);
            
            if (content.style.display === 'none' || !content.style.display) {{
                content.style.display = 'block';
                icon.textContent = '▼';
            }} else {{
                content.style.display = 'none';
                icon.textContent = '▶';
            }}
        }}
        
        function toggleFailure(testId) {{
            const details = document.getElementById(`failure-${{testId}}`);
            if (details.style.display === 'none' || !details.style.display) {{
                details.style.display = 'block';
            }} else {{
                details.style.display = 'none';
            }}
        }}
        
        function expandAll() {{
            document.querySelectorAll('.suite-tests').forEach(el => {{
                el.style.display = 'block';
            }});
            document.querySelectorAll('.suite-icon').forEach(icon => {{
                icon.textContent = '▼';
            }});
        }}
        
        function collapseAll() {{
            document.querySelectorAll('.suite-tests').forEach(el => {{
                el.style.display = 'none';
            }});
            document.querySelectorAll('.suite-icon').forEach(icon => {{
                icon.textContent = '▶';
            }});
        }}
        
        function getCoverageClass(coverage) {{
            if (coverage >= 95) return 'badge-excellent';
            if (coverage >= 85) return 'badge-good';
            if (coverage >= 70) return 'badge-fair';
            if (coverage >= 50) return 'badge-poor';
            return 'badge-bad';
        }}
        
        function getCoverageColorClass(coverage) {{
            if (coverage >= 90) return 'coverage-90';
            if (coverage >= 80) return 'coverage-80';
            if (coverage >= 70) return 'coverage-70';
            if (coverage >= 60) return 'coverage-60';
            return 'coverage-below';
        }}
    </script>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📊 Test Coverage Report</h1>
            <div class="subtitle">Comprehensive analysis of test execution results</div>
            
            <div class="overall-coverage">
                <div class="coverage-card">
                    <h3>Overall Coverage</h3>
                    <div class="coverage-percentage {self.get_coverage_class(self.overall_coverage)}">
                        {self.overall_coverage:.1f}%
                    </div>
                    <div class="progress-bar">
                        <div class="progress-fill" style="width: {self.overall_coverage}%"></div>
                    </div>
                    <p>{self.passed_tests} of {self.total_tests} tests passed</p>
                </div>
                
                <div class="coverage-card">
                    <h3>Test Statistics</h3>
                    <div class="stats-grid">
                        <div class="stat-item">
                            <span>Total Tests</span>
                            <span class="stat-number stat-total">{self.total_tests}</span>
                        </div>
                        <div class="stat-item">
                            <span>Passed</span>
                            <span class="stat-number stat-passed">{self.passed_tests}</span>
                        </div>
                        <div class="stat-item">
                            <span>Failed</span>
                            <span class="stat-number stat-failed">{self.failed_tests}</span>
                        </div>
                        <div class="stat-item">
                            <span>Success Rate</span>
                            <span class="stat-number stat-passed">{(self.passed_tests/self.total_tests*100 if self.total_tests > 0 else 0):.1f}%</span>
                        </div>
                    </div>
                </div>
            </div>
        </div>
        
        <div class="controls">
            <button class="btn btn-primary" onclick="expandAll()">Expand All Suites</button>
            <button class="btn btn-secondary" onclick="collapseAll()">Collapse All Suites</button>
            <button class="btn btn-warning" onclick="window.print()">Print Report</button>
        </div>
        
        <div class="section">
            <div class="section-title">
                <span>📁 Test Categories</span>
                <span>Coverage by Module</span>
            </div>
            
            <div class="category-grid">
'''
        
        # Сортируем категории по покрытию
        sorted_categories = sorted(self.categories.items(), 
                                 key=lambda x: x[1]['coverage'], 
                                 reverse=True)
        
        for category_name, category_data in sorted_categories:
            coverage = category_data['coverage']
            badge_class = self.get_badge_class(coverage)
            
            html_content += f'''
                <div class="category-card">
                    <div class="category-header">
                        <h4>{category_name}</h4>
                        <span class="coverage-badge {badge_class}">{coverage:.1f}%</span>
                    </div>
                    <div class="progress-bar">
                        <div class="progress-fill" style="width: {coverage}%"></div>
                    </div>
                    <p>{category_data['passed']} of {category_data['total']} tests passed</p>
                    <p class="timestamp">Modules: {', '.join(category_data['suites'])}</p>
                </div>
'''
        
        html_content += '''
            </div>
        </div>
        
        <div class="section">
            <div class="section-title">
                <span>🔍 Detailed Test Results</span>
                <span>Click to expand/collapse</span>
            </div>
            
            <div class="suite-grid">
'''
        
        for idx, suite in enumerate(self.suites):
            coverage = suite['coverage']
            badge_class = self.get_badge_class(coverage)
            
            html_content += f'''
                <div class="suite-card">
                    <div class="suite-header" onclick="toggleSuite({idx})">
                        <div>
                            <strong>{suite['name']}</strong>
                            <div style="font-size: 0.9em; color: #666;">
                                {suite['passed_tests']} passed, {suite['failed_tests']} failed
                            </div>
                        </div>
                        <div>
                            <span class="coverage-badge {badge_class}" style="margin-right: 10px;">
                                {coverage:.1f}%
                            </span>
                            <span id="suite-icon-{idx}" class="suite-icon">▶</span>
                        </div>
                    </div>
                    
                    <div class="suite-tests" id="suite-tests-{idx}" style="display: none;">
'''
            
            for test_idx, test in enumerate(suite['tests']):
                test_id = f"{idx}-{test_idx}"
                status_class = 'test-passed' if test['passed'] else 'test-failed'
                status_text = 'PASSED' if test['passed'] else 'FAILED'
                status_badge = 'status-passed' if test['passed'] else 'status-failed'
                
                html_content += f'''
                        <div class="test-item {status_class}">
                            <div>
                                <strong>{test['name']}</strong><br>
                                <small>Time: {test['time']:.3f}s</small>
                            </div>
                            <div>
                                <span class="test-status {status_badge}">{status_text}</span>
                                {'' if test['passed'] else f'<button onclick="toggleFailure(\'{test_id}\')" style="margin-left: 5px; padding: 2px 8px; font-size: 0.8em;">Details</button>'}
                            </div>
                        </div>
'''
                
                if not test['passed'] and test['failure'] is not None:
                    failure_msg = html.escape(test['failure'].attrib.get('message', ''))
                    failure_text = html.escape(test['failure'].text or '') if test['failure'].text else ''
                    
                    html_content += f'''
                        <div class="failure-details" id="failure-{test_id}" style="display: none;">
                            <strong>Failure Message:</strong><br>
                            {failure_msg}<br><br>
                            <strong>Details:</strong><br>
                            {failure_text}
                        </div>
'''
            
            html_content += '''
                    </div>
                </div>
'''
        
        html_content += f'''
            </div>
        </div>
        
        <div class="section">
            <div class="section-title">
                <span>📈 Coverage Summary</span>
                <span>Performance Metrics</span>
            </div>
            
            <div class="stats-grid">
                <div class="stat-item">
                    <span>Execution Time</span>
                    <span class="stat-number">{(sum(s['time'] for s in self.suites)):.2f}s</span>
                    <small>Total test execution time</small>
                </div>
                <div class="stat-item">
                    <span>Avg Test Time</span>
                    <span class="stat-number">{(sum(s['time'] for s in self.suites)/self.total_tests if self.total_tests > 0 else 0):.3f}s</span>
                    <small>Average per test</small>
                </div>
                <div class="stat-item">
                    <span>Test Suites</span>
                    <span class="stat-number">{len(self.suites)}</span>
                    <small>Number of test suites</small>
                </div>
                <div class="stat-item">
                    <span>Coverage Grade</span>
                    <span class="stat-number">{self.get_coverage_grade(self.overall_coverage)}</span>
                    <small>Based on coverage percentage</small>
                </div>
            </div>
            
            <div style="margin-top: 20px; padding: 15px; background: #f8f9fa; border-radius: 8px;">
                <h4>Coverage Legend:</h4>
                <div style="display: flex; gap: 15px; margin-top: 10px; flex-wrap: wrap;">
                    <div><span class="coverage-badge badge-excellent" style="margin-right: 5px;">Excellent</span> 95-100%</div>
                    <div><span class="coverage-badge badge-good" style="margin-right: 5px;">Good</span> 85-94%</div>
                    <div><span class="coverage-badge badge-fair" style="margin-right: 5px;">Fair</span> 70-84%</div>
                    <div><span class="coverage-badge badge-poor" style="margin-right: 5px;">Poor</span> 50-69%</div>
                    <div><span class="coverage-badge badge-bad" style="margin-right: 5px;">Bad</span> Below 50%</div>
                </div>
            </div>
        </div>
        
        <div class="footer">
            <p>Generated on {timestamp} | Test Coverage Report v1.0</p>
            <p>Total execution time: {(sum(s['time'] for s in self.suites)):.2f} seconds</p>
        </div>
    </div>
    
    <script>
        // Применяем цветовые классы для покрытия
        document.querySelectorAll('.coverage-percentage').forEach(el => {{
            const coverage = parseFloat(el.textContent);
            el.classList.add(getCoverageColorClass(coverage));
        }});
        
        // Инициализация
        setTimeout(() => {{
            document.querySelectorAll('.progress-fill').forEach(bar => {{
                const width = bar.style.width;
                bar.style.width = '0';
                setTimeout(() => {{
                    bar.style.width = width;
                    bar.style.transition = 'width 1.5s ease-in-out';
                }}, 100);
            }});
        }}, 500);
    </script>
</body>
</html>
'''
        
        try:
            with open(html_file, 'w', encoding='utf-8') as f:
                f.write(html_content)
            print(f"✅ Coverage report generated: {html_file}")
            
            # Сохраняем JSON данные для возможного дальнейшего использования
            json_file = html_file.replace('.html', '.json')
            self.save_json_data(json_file)
            
            return True
        except Exception as e:
            print(f"❌ Error writing HTML file: {e}")
            return False
    
    def save_json_data(self, json_file):
        """Сохраняет данные отчета в JSON формате"""
        report_data = {
            'timestamp': datetime.datetime.now().isoformat(),
            'overall_coverage': self.overall_coverage,
            'total_tests': self.total_tests,
            'passed_tests': self.passed_tests,
            'failed_tests': self.failed_tests,
            'suites': self.suites,
            'categories': self.categories,
            'coverage_grade': self.get_coverage_grade(self.overall_coverage)
        }
        
        try:
            with open(json_file, 'w', encoding='utf-8') as f:
                json.dump(report_data, f, indent=2, ensure_ascii=False)
            print(f"📊 JSON data saved: {json_file}")
        except Exception as e:
            print(f"Warning: Could not save JSON data: {e}")
    
    def get_coverage_class(self, coverage):
        """Возвращает CSS класс для покрытия"""
        if coverage >= 95:
            return 'coverage-100'
        elif coverage >= 90:
            return 'coverage-90'
        elif coverage >= 80:
            return 'coverage-80'
        elif coverage >= 70:
            return 'coverage-70'
        elif coverage >= 60:
            return 'coverage-60'
        else:
            return 'coverage-below'
    
    def get_badge_class(self, coverage):
        """Возвращает CSS класс для бейджа покрытия"""
        if coverage >= 95:
            return 'badge-excellent'
        elif coverage >= 85:
            return 'badge-good'
        elif coverage >= 70:
            return 'badge-fair'
        elif coverage >= 50:
            return 'badge-poor'
        else:
            return 'badge-bad'
    
    def get_coverage_grade(self, coverage):
        """Возвращает буквенную оценку покрытия"""
        if coverage >= 90:
            return 'A'
        elif coverage >= 80:
            return 'B'
        elif coverage >= 70:
            return 'C'
        elif coverage >= 60:
            return 'D'
        else:
            return 'F'
    
    def print_console_summary(self):
        """Выводит краткую сводку в консоль"""
        print("\n" + "="*60)
        print("TEST COVERAGE SUMMARY")
        print("="*60)
        print(f"Overall Coverage: {self.overall_coverage:.1f}%")
        print(f"Total Tests: {self.total_tests}")
        print(f"Passed: {self.passed_tests} ({self.passed_tests/self.total_tests*100:.1f}%)")
        print(f"Failed: {self.failed_tests} ({self.failed_tests/self.total_tests*100:.1f}%)")
        print(f"Test Suites: {len(self.suites)}")
        
        print("\nCoverage by Category:")
        print("-"*40)
        for category, data in sorted(self.categories.items(), 
                                    key=lambda x: x[1]['coverage'], 
                                    reverse=True):
            print(f"{category:15} {data['coverage']:6.1f}% ({data['passed']:3}/{data['total']:3})")
        
        print("\nCoverage by Test Suite:")
        print("-"*40)
        for suite in sorted(self.suites, key=lambda x: x['coverage'], reverse=True):
            status = "✓" if suite['coverage'] >= 80 else "⚠" if suite['coverage'] >= 50 else "✗"
            print(f"{status} {suite['name']:25} {suite['coverage']:6.1f}%")

def main():
    """Основная функция"""
    print("🔍 Google Test Coverage Analyzer")
    print("="*40)
    
    # Проверяем аргументы командной строки
    xml_file = "test_results.xml"
    html_file = "coverage_report.html"
    
    if len(sys.argv) > 1:
        xml_file = sys.argv[1]
    if len(sys.argv) > 2:
        html_file = sys.argv[2]
    
    # Проверяем существование XML файла
    if not os.path.exists(xml_file):
        print(f"❌ Error: XML file '{xml_file}' not found!")
        print("Run tests first: ./tests_gtest --gtest_output=xml:test_results.xml")
        sys.exit(1)
    
    # Анализируем XML
    analyzer = TestCoverageAnalyzer()
    
    print(f"Analyzing: {xml_file}")
    if not analyzer.analyze_xml(xml_file):
        sys.exit(1)
    
    # Выводим сводку в консоль
    analyzer.print_console_summary()
    
    # Генерируем HTML отчет
    print(f"\nGenerating HTML report: {html_file}")
    if analyzer.generate_html_report(html_file):
        print("\n✅ Report generated successfully!")
        print(f"📂 Open '{html_file}' in your browser.")
        
        # Выводим рекомендации
        print("\n📋 Recommendations:")
        if analyzer.overall_coverage < 70:
            print("  ⚠  Coverage is below 70%. Consider adding more tests.")
        if analyzer.failed_tests > 0:
            print(f"  🔧 Fix {analyzer.failed_tests} failing test(s).")
        if analyzer.overall_coverage >= 90:
            print("  🎉 Excellent coverage! Keep up the good work!")
    else:
        print("❌ Failed to generate report")
        sys.exit(1)

if __name__ == "__main__":
    main()
