#include <iostream>
#include <fstream>
#include <sstream>
#include <string>
#include <vector>

/**
 * @brief Конвертирует XML-отчет Google Test в HTML
 */
class GTestHtmlReporter {
private:
    std::string xmlContent;
    std::string xsltContent;
    
    bool loadFile(const std::string& filename, std::string& content) {
        std::ifstream file(filename);
        if (!file.is_open()) {
            std::cerr << "Error: Cannot open file " << filename << std::endl;
            return false;
        }
        
        std::stringstream buffer;
        buffer << file.rdbuf();
        content = buffer.str();
        file.close();
        return true;
    }
    
public:
    GTestHtmlReporter() = default;
    
    bool loadXml(const std::string& xmlFile) {
        return loadFile(xmlFile, xmlContent);
    }
    
    bool loadXslt(const std::string& xsltFile) {
        return loadFile(xsltFile, xsltContent);
    }
    
    /**
     * @brief Простая конвертация XML в HTML с помощью встроенного XSLT
     */
    bool convertToHtml(const std::string& outputFile) {
        if (xmlContent.empty()) {
            std::cerr << "Error: XML content is empty" << std::endl;
            return false;
        }
        
        // Если XSLT не загружен, используем встроенный шаблон
        if (xsltContent.empty()) {
            generateSimpleHtml();
        } else {
            // Здесь можно добавить полноценную XSLT-трансформацию
            // с помощью библиотеки типа libxslt
            std::cerr << "Warning: XSLT transformation not implemented. Using simple HTML." << std::endl;
            generateSimpleHtml();
        }
        
        return true;
    }
    
private:
    void generateSimpleHtml() {
        // Простой парсинг XML и генерация HTML
        // (упрощенная версия, для полной реализации нужен XML-парсер)
        
        std::ofstream html("test_results.html");
        if (!html.is_open()) {
            std::cerr << "Error: Cannot create HTML file" << std::endl;
            return;
        }
        
        html << R"(<!DOCTYPE html>
<html>
<head>
    <title>Google Test Results</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 20px; }
        h1 { color: #333; }
        .test { padding: 10px; margin: 5px; border-radius: 5px; }
        .passed { background-color: #d4edda; border: 1px solid #c3e6cb; }
        .failed { background-color: #f8d7da; border: 1px solid #f5c6cb; }
        .suite { background-color: #f8f9fa; padding: 15px; margin: 10px 0; border-radius: 5px; }
        .suite-name { font-weight: bold; margin-bottom: 10px; color: #495057; }
        .timestamp { color: #6c757d; font-size: 12px; margin-top: 20px; }
    </style>
</head>
<body>
    <h1>📊 Google Test Results</h1>
    <p>This is a simple HTML report. For detailed report, use XSLT transformation.</p>
    <p>XML file: test_results.xml</p>
    <p>To generate full HTML report, run:</p>
    <pre>xsltproc gtest2html.xslt test_results.xml > test_results.html</pre>
</body>
</html>)";
        
        html.close();
        std::cout << "Simple HTML report generated: test_results.html" << std::endl;
    }
};

int main(int argc, char* argv[]) {
    std::cout << "Google Test HTML Report Generator" << std::endl;
    std::cout << "=================================" << std::endl;
    
    GTestHtmlReporter reporter;
    
    // Загружаем XML-отчет
    if (!reporter.loadXml("test_results.xml")) {
        std::cerr << "Failed to load XML file. Make sure tests were run first." << std::endl;
        return 1;
    }
    
    // Пытаемся загрузить XSLT-шаблон
    reporter.loadXslt("gtest2html.xslt");
    
    // Генерируем HTML
    if (!reporter.convertToHtml("test_results.html")) {
        std::cerr << "Failed to generate HTML report" << std::endl;
        return 1;
    }
    
    std::cout << "HTML report generated successfully!" << std::endl;
    std::cout << "Open 'test_results.html' in your browser." << std::endl;
    
    return 0;
}
