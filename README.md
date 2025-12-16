# Katana MCP Server

MCP Server để tích hợp Katana web crawler của ProjectDiscovery với Claude Desktop.

## Giới thiệu

Katana là một công cụ web crawling mạnh mẽ từ ProjectDiscovery, được thiết kế để khám phá các endpoints, đường dẫn và tài nguyên ẩn trên các trang web. MCP Server này cho phép Claude Desktop sử dụng Katana thông qua Model Context Protocol.

## Yêu cầu

- Python 3.10 trở lên
- Go 1.21 trở lên (để cài đặt Katana)
- Katana đã được cài đặt

## Cài đặt

### 1. Cài đặt Katana

```bash
go install github.com/projectdiscovery/katana/cmd/katana@latest
```

Kiểm tra cài đặt:
```bash
katana --version
```

### 2. Cài đặt MCP Server

Clone repository này hoặc tải về code, sau đó:

```bash
cd katana-server
pip install -r requirements.txt
```

### 3. Cấu hình Claude Desktop

Mở Claude Desktop và điều hướng đến:
- **File** → **Settings** → **Developer** → **Edit Config**

Thêm cấu hình sau vào file config (thường ở `%APPDATA%\Claude\claude_desktop_config.json` trên Windows):

```json
{
  "mcpServers": {
    "katana": {
      "command": "python",
      "args": [
        "/path/to/katana-server/katana_server.py"
      ]
    }
  }
}
```

**Lưu ý:** Thay đổi đường dẫn `/path/to/katana-server/katana_server.py` cho phù hợp với hệ thống của bạn.

**Trên Windows:** Bạn có thể cần sử dụng đường dẫn đầy đủ đến Python:
```json
{
  "mcpServers": {
    "katana": {
      "command": "C:\\Python311\\python.exe",
      "args": [
        "C:\\path\\to\\katana-server\\katana_server.py"
      ]
    }
  }
}
```

**Trên macOS/Linux:**
```json
{
  "mcpServers": {
    "katana": {
      "command": "python3",
      "args": [
        "/path/to/katana-server/katana_server.py"
      ]
    }
  }
}
```

### 4. Khởi động lại Claude Desktop

Sau khi cấu hình, khởi động lại Claude Desktop để áp dụng thay đổi.

## Sử dụng

Sau khi cấu hình thành công, bạn có thể yêu cầu Claude sử dụng Katana để crawl các trang web:

### Ví dụ sử dụng:

1. **Crawl một URL đơn giản:**
   ```
   Hãy crawl trang web https://example.com bằng Katana
   ```

2. **Crawl với các tùy chọn:**
   ```
   Crawl https://example.com với độ sâu 3, sử dụng headless browser và crawl JavaScript
   ```

3. **Crawl nhiều URLs:**
   ```
   Crawl các URLs sau: https://example.com, https://test.com với độ sâu 2
   ```

4. **Kiểm tra version Katana:**
   ```
   Kiểm tra phiên bản Katana đã cài đặt
   ```

## Các Tools có sẵn

### 1. `katana_crawl`
Crawl một URL hoặc danh sách URLs với các tùy chọn:
- `url`: URL mục tiêu (bắt buộc)
- `urls`: Danh sách URLs (tùy chọn, thay thế cho url)
- `depth`: Độ sâu crawl (mặc định: 2)
- `concurrency`: Số requests đồng thời (mặc định: 10)
- `scope`: Phạm vi crawl - `subs`, `folder`, `domain`, `any` (mặc định: `folder`)
- `headless`: Sử dụng headless browser (mặc định: false)
- `js_crawl`: Crawl JavaScript files (mặc định: false)
- `form_fill`: Tự động điền form (ví dụ: "username=admin&password=admin")
- `output_format`: `json` hoặc `text` (mặc định: `json`)
- `store_response`: Lưu response body (mặc định: false)
- `store_response_dir`: Thư mục lưu responses
- `filter_status`: Lọc theo status code (ví dụ: "200,301,302")
- `filter_regex`: Lọc URLs theo regex
- `exclude_regex`: Loại trừ URLs theo regex

### 2. `katana_crawl_from_file`
Crawl từ file chứa danh sách URLs:
- `file_path`: Đường dẫn đến file (bắt buộc)
- `depth`: Độ sâu crawl
- `concurrency`: Số requests đồng thời
- `scope`: Phạm vi crawl
- `output_format`: Định dạng output

### 3. `katana_check_version`
Kiểm tra phiên bản Katana đã cài đặt.

## Ví dụ nâng cao

### Crawl với JavaScript và Headless Browser:
```
Crawl https://example.com với headless browser, crawl JavaScript files, độ sâu 3
```

### Crawl và lưu responses:
```
Crawl https://example.com và lưu tất cả responses vào thư mục ./responses
```

### Crawl với filter:
```
Crawl https://example.com và chỉ lấy các URLs có status code 200 hoặc 301
```

## Troubleshooting

### Lỗi: "Katana chưa được cài đặt"
- Đảm bảo Katana đã được cài đặt và có trong PATH
- Kiểm tra bằng lệnh: `katana --version`

### Lỗi: "Command not found"
- Kiểm tra đường dẫn đến Python trong config
- Đảm bảo file `katana_server.py` có quyền thực thi

### Lỗi kết nối MCP
- Khởi động lại Claude Desktop
- Kiểm tra log trong Claude Desktop để xem lỗi chi tiết
- Đảm bảo Python và các dependencies đã được cài đặt đúng

## Tài liệu tham khảo

- [Katana Documentation](https://docs.projectdiscovery.io/opensource/katana/)
- [Katana GitHub](https://github.com/projectdiscovery/katana)
- [Model Context Protocol](https://modelcontextprotocol.io/)

## License

MIT License

