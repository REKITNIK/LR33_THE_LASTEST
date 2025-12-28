<?xml version="1.0" encoding="UTF-8"?>
<xsl:stylesheet version="1.0" xmlns:xsl="http://www.w3.org/1999/XSL/Transform">
<xsl:output method="html" indent="yes"/>

<xsl:template match="/">
<html>
<head>
    <title>Google Test Results</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            margin: 20px;
            background-color: #f5f5f5;
        }
        h1 {
            color: #333;
            border-bottom: 2px solid #4CAF50;
            padding-bottom: 10px;
        }
        .summary {
            background-color: #fff;
            border: 1px solid #ddd;
            border-radius: 5px;
            padding: 15px;
            margin-bottom: 20px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        .stats {
            display: flex;
            gap: 20px;
            margin-top: 10px;
        }
        .stat-box {
            padding: 10px 20px;
            border-radius: 5px;
            color: white;
            font-weight: bold;
        }
        .passed { background-color: #4CAF50; }
        .failed { background-color: #f44336; }
        .total { background-color: #2196F3; }
        .time { background-color: #FF9800; }
        
        .test-suite {
            background-color: white;
            border: 1px solid #ddd;
            border-radius: 5px;
            margin-bottom: 15px;
            overflow: hidden;
        }
        .suite-header {
            background-color: #e9ecef;
            padding: 10px 15px;
            font-weight: bold;
            cursor: pointer;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        .suite-header:hover {
            background-color: #dee2e6;
        }
        
        .test-case {
            padding: 10px 15px;
            border-bottom: 1px solid #eee;
        }
        .test-case:last-child {
            border-bottom: none;
        }
        .test-name {
            font-weight: bold;
            margin-bottom: 5px;
        }
        .test-status {
            display: inline-block;
            padding: 3px 8px;
            border-radius: 3px;
            font-size: 12px;
            font-weight: bold;
        }
        .status-passed {
            background-color: #d4edda;
            color: #155724;
        }
        .status-failed {
            background-color: #f8d7da;
            color: #721c24;
        }
        .failure-details {
            background-color: #f8f9fa;
            border-left: 4px solid #dc3545;
            padding: 10px;
            margin-top: 10px;
            font-family: monospace;
            white-space: pre-wrap;
        }
        .timestamp {
            color: #6c757d;
            font-size: 12px;
            margin-top: 20px;
            text-align: center;
        }
        
        .toggle-btn {
            background: none;
            border: none;
            font-size: 20px;
            cursor: pointer;
        }
    </style>
    <script>
        function toggleSuite(element) {
            const content = element.nextElementSibling;
            const button = element.querySelector('.toggle-btn');
            
            if (content.style.display === 'none') {
                content.style.display = 'block';
                button.textContent = '−';
            } else {
                content.style.display = 'none';
                button.textContent = '+';
            }
        }
        
        function expandAll() {
            document.querySelectorAll('.suite-content').forEach(el => {
                el.style.display = 'block';
            });
            document.querySelectorAll('.toggle-btn').forEach(btn => {
                btn.textContent = '−';
            });
        }
        
        function collapseAll() {
            document.querySelectorAll('.suite-content').forEach(el => {
                el.style.display = 'none';
            });
            document.querySelectorAll('.toggle-btn').forEach(btn => {
                btn.textContent = '+';
            });
        }
    </script>
</head>
<body>
    <h1>📊 Google Test Results</h1>
    
    <div class="summary">
        <h2>Test Summary</h2>
        <div class="stats">
            <div class="stat-box total">
                Total Tests: <xsl:value-of select="testsuites/@tests"/>
            </div>
            <div class="stat-box passed">
                Passed: <xsl:value-of select="testsuites/@tests - testsuites/@failures - testsuites/@errors"/>
            </div>
            <div class="stat-box failed">
                Failed: <xsl:value-of select="testsuites/@failures + testsuites/@errors"/>
            </div>
            <div class="stat-box time">
                Time: <xsl:value-of select="format-number(testsuites/@time, '0.000')"/>s
            </div>
        </div>
        
        <div style="margin-top: 15px;">
            <button onclick="expandAll()" style="padding: 5px 10px; margin-right: 10px;">Expand All</button>
            <button onclick="collapseAll()" style="padding: 5px 10px;">Collapse All</button>
        </div>
    </div>
    
    <xsl:apply-templates select="testsuites/testsuite"/>
    
    <div class="timestamp">
        Generated on: <xsl:value-of select="testsuites/@timestamp"/><br/>
        Test Suite: <xsl:value-of select="testsuites/@name"/>
    </div>
</body>
</html>
</xsl:template>

<xsl:template match="testsuite">
    <div class="test-suite">
        <div class="suite-header" onclick="toggleSuite(this)">
            <span>
                📁 <xsl:value-of select="@name"/> 
                (<xsl:value-of select="@tests"/> tests, 
                <xsl:value-of select="@failures"/> failures)
            </span>
            <button class="toggle-btn">−</button>
        </div>
        <div class="suite-content">
            <xsl:apply-templates select="testcase"/>
        </div>
    </div>
</xsl:template>

<xsl:template match="testcase">
    <div class="test-case">
        <div class="test-name">✓ <xsl:value-of select="@name"/></div>
        <div>
            <span class="test-status status-passed">PASSED</span>
            <span style="margin-left: 10px; color: #6c757d; font-size: 12px;">
                Time: <xsl:value-of select="format-number(@time, '0.000')"/>s
            </span>
        </div>
        
        <xsl:if test="failure">
            <div style="margin-top: 5px;">
                <span class="test-status status-failed">FAILED</span>
            </div>
            <div class="failure-details">
                <xsl:value-of select="failure/@message"/><br/>
                <xsl:value-of select="failure"/>
            </div>
        </xsl:if>
    </div>
</xsl:template>
</xsl:stylesheet>
