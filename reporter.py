"""
HTML report generation for automation tests
"""
import os
from datetime import datetime
from typing import List
from models import AutomationTest


class Reporter:
    """Generates HTML reports for automation tests"""
    
    def __init__(self, tests: List[AutomationTest], output_dir: str):
        self.tests = tests
        self.output_dir = output_dir
    
    def generate_html_report(self) -> str:
        """Generate HTML report"""
        total_tests = len(self.tests)
        passed_tests = sum(1 for t in self.tests if t.status == "passed")
        failed_tests = total_tests - passed_tests
        overall_status = "passed" if failed_tests == 0 else "failed"
        
        # Calculate total duration
        total_duration = sum(t.calculate_duration() for t in self.tests)
        
        # Get screenshot paths relative to report
        def get_screenshot_path(test):
            if test.screenshot:
                return os.path.relpath(test.screenshot, self.output_dir)
            return None
        
        # Get video paths relative to report
        def get_video_path(test):
            if test.video:
                return os.path.relpath(test.video, self.output_dir)
            return None
        
        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Automation Test Report</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            background: #f5f5f5;
            color: #333;
            line-height: 1.6;
            padding: 20px;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            overflow: hidden;
        }}
        .header {{
            background: {'#28a745' if overall_status == 'passed' else '#dc3545'};
            color: white;
            padding: 30px;
            text-align: center;
        }}
        .header h1 {{
            font-size: 2em;
            margin-bottom: 10px;
        }}
        .header .status {{
            font-size: 1.2em;
            opacity: 0.9;
        }}
        .summary {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            padding: 30px;
            background: #f8f9fa;
        }}
        .summary-item {{
            text-align: center;
            padding: 20px;
            background: white;
            border-radius: 6px;
            box-shadow: 0 1px 3px rgba(0,0,0,0.1);
        }}
        .summary-item .value {{
            font-size: 2.5em;
            font-weight: bold;
            color: #007bff;
        }}
        .summary-item .label {{
            color: #666;
            margin-top: 5px;
        }}
        .tests {{
            padding: 30px;
        }}
        .test-card {{
            border: 1px solid #dee2e6;
            border-radius: 6px;
            margin-bottom: 20px;
            overflow: hidden;
            transition: box-shadow 0.3s;
        }}
        .test-card:hover {{
            box-shadow: 0 4px 8px rgba(0,0,0,0.1);
        }}
        .test-header {{
            padding: 20px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }}
        .test-header.passed {{
            background: #d4edda;
            border-left: 4px solid #28a745;
        }}
        .test-header.failed {{
            background: #f8d7da;
            border-left: 4px solid #dc3545;
        }}
        .test-header h3 {{
            color: #333;
            font-size: 1.2em;
        }}
        .test-status {{
            padding: 5px 15px;
            border-radius: 20px;
            font-weight: bold;
            font-size: 0.9em;
            text-transform: uppercase;
        }}
        .status-passed {{
            background: #28a745;
            color: white;
        }}
        .status-failed {{
            background: #dc3545;
            color: white;
        }}
        .test-body {{
            padding: 20px;
        }}
        .test-info {{
            margin-bottom: 15px;
        }}
        .test-info p {{
            margin: 5px 0;
            color: #666;
        }}
        .test-info strong {{
            color: #333;
        }}
        .error-message {{
            background: #fff3cd;
            border-left: 4px solid #ffc107;
            padding: 15px;
            margin-top: 15px;
            border-radius: 4px;
        }}
        .screenshot {{
            margin-top: 20px;
            text-align: center;
        }}
        .screenshot img {{
            max-width: 100%;
            border: 1px solid #dee2e6;
            border-radius: 4px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        }}
        .video {{
            margin-top: 20px;
            text-align: center;
        }}
        .video video {{
            max-width: 100%;
            border: 1px solid #dee2e6;
            border-radius: 4px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        }}
        .video a {{
            display: inline-block;
            margin-top: 10px;
            color: #007bff;
            text-decoration: none;
        }}
        .video a:hover {{
            text-decoration: underline;
        }}
        .timestamp {{
            text-align: center;
            padding: 20px;
            color: #666;
            font-size: 0.9em;
            border-top: 1px solid #dee2e6;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🚀 Automation Test Report</h1>
            <div class="status">
                {'✅ All Tests Passed' if overall_status == 'passed' else '❌ Some Tests Failed'}
            </div>
        </div>
        
        <div class="summary">
            <div class="summary-item">
                <div class="value">{total_tests}</div>
                <div class="label">Total Tests</div>
            </div>
            <div class="summary-item">
                <div class="value" style="color: #28a745;">{passed_tests}</div>
                <div class="label">Passed</div>
            </div>
            <div class="summary-item">
                <div class="value" style="color: #dc3545;">{failed_tests}</div>
                <div class="label">Failed</div>
            </div>
            <div class="summary-item">
                <div class="value">{total_duration:.2f}s</div>
                <div class="label">Total Duration</div>
            </div>
        </div>
        
        <div class="tests">
            <h2>Test Results</h2>
"""
        
        for test in self.tests:
            screenshot_path = get_screenshot_path(test)
            video_path = get_video_path(test)
            html += f"""
            <div class="test-card">
                <div class="test-header {test.status}">
                    <h3>{test.name}</h3>
                    <span class="test-status status-{test.status}">{test.status.upper()}</span>
                </div>
                <div class="test-body">
                    <div class="test-info">
                        <p><strong>URL:</strong> <a href="{test.url}" target="_blank">{test.url}</a></p>
                        <p><strong>Final URL:</strong> {test.result.get('url', 'N/A')}</p>
                        <p><strong>Page Title:</strong> {test.result.get('title', 'N/A')}</p>
                        <p><strong>Duration:</strong> {test.calculate_duration():.2f} seconds</p>
                    </div>
"""
            if test.error:
                html += f"""
                    <div class="error-message">
                        <strong>Error:</strong> {test.error}
                    </div>
"""
            if screenshot_path:
                html += f"""
                    <div class="screenshot">
                        <h4>Screenshot</h4>
                        <img src="{screenshot_path}" alt="Screenshot of {test.name}">
                    </div>
"""
            if video_path:
                html += f"""
                    <div class="video">
                        <h4>Video Recording</h4>
                        <video controls width="100%" style="max-width: 800px;">
                            <source src="{video_path}" type="video/webm">
                            Your browser does not support the video tag.
                        </video>
                        <p><a href="{video_path}" download>Download Video</a></p>
                    </div>
"""
            html += """
                </div>
            </div>
"""
        
        html += f"""
        </div>
        
        <div class="timestamp">
            Report generated at {datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')}
        </div>
    </div>
</body>
</html>
"""
        
        return html
    
    def save_report(self):
        """Save HTML report to file"""
        html = self.generate_html_report()
        report_path = os.path.join(self.output_dir, "report.html")
        with open(report_path, "w", encoding="utf-8") as f:
            f.write(html)
        print(f"📄 HTML report saved to: {report_path}")
        return report_path

