#!/usr/bin/env python3
"""
Katana MCP Server
MCP server để tích hợp Katana web crawler với Claude
"""

import asyncio
import json
import subprocess
import sys
from pathlib import Path
from typing import Any, Optional, List
import tempfile
import os

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent
import mcp.types as types


# Khởi tạo MCP server
app = Server("katana-server")


def check_katana_installed() -> bool:
    """Kiểm tra xem Katana đã được cài đặt chưa"""
    try:
        result = subprocess.run(
            ["katana", "--version"],
            capture_output=True,
            text=True,
            timeout=5
        )
        return result.returncode == 0
    except (subprocess.TimeoutExpired, FileNotFoundError):
        return False


@app.list_tools()
async def list_tools() -> List[Tool]:
    """Liệt kê các tools có sẵn"""
    return [
        Tool(
            name="katana_crawl",
            description="Chạy Katana để crawl một URL hoặc danh sách URLs. Trả về các URLs, endpoints, và thông tin được phát hiện.",
            inputSchema={
                "type": "object",
                "properties": {
                    "url": {
                        "type": "string",
                        "description": "URL mục tiêu để crawl (ví dụ: https://example.com)"
                    },
                    "urls": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Danh sách URLs để crawl (tùy chọn, thay thế cho url đơn)"
                    },
                    "depth": {
                        "type": "integer",
                        "description": "Độ sâu crawl (default: 2)",
                        "default": 2
                    },
                    "concurrency": {
                        "type": "integer",
                        "description": "Số lượng requests đồng thời (default: 10)",
                        "default": 10
                    },
                    "scope": {
                        "type": "string",
                        "description": "Scope cho crawl: 'subs' (subdomain), 'folder' (folder), 'domain' (domain), 'any' (any)",
                        "enum": ["subs", "folder", "domain", "any"],
                        "default": "folder"
                    },
                    "headless": {
                        "type": "boolean",
                        "description": "Sử dụng headless browser để crawl JavaScript (default: false)",
                        "default": false
                    },
                    "js_crawl": {
                        "type": "boolean",
                        "description": "Crawl JavaScript files để tìm endpoints (default: false)",
                        "default": false
                    },
                    "form_fill": {
                        "type": "string",
                        "description": "Tự động điền form với giá trị (ví dụ: 'username=admin&password=admin')",
                        "default": ""
                    },
                    "output_format": {
                        "type": "string",
                        "description": "Định dạng output: 'json' hoặc 'text'",
                        "enum": ["json", "text"],
                        "default": "json"
                    },
                    "store_response": {
                        "type": "boolean",
                        "description": "Lưu response body (default: false)",
                        "default": false
                    },
                    "store_response_dir": {
                        "type": "string",
                        "description": "Thư mục để lưu responses (chỉ khi store_response=true)"
                    },
                    "filter_status": {
                        "type": "string",
                        "description": "Lọc theo status code (ví dụ: '200,301,302')"
                    },
                    "filter_regex": {
                        "type": "string",
                        "description": "Lọc URLs theo regex pattern"
                    },
                    "exclude_regex": {
                        "type": "string",
                        "description": "Loại trừ URLs theo regex pattern"
                    }
                }
            }
        ),
        Tool(
            name="katana_crawl_from_file",
            description="Chạy Katana crawl từ file chứa danh sách URLs",
            inputSchema={
                "type": "object",
                "properties": {
                    "file_path": {
                        "type": "string",
                        "description": "Đường dẫn đến file chứa URLs (mỗi URL một dòng)"
                    },
                    "depth": {
                        "type": "integer",
                        "description": "Độ sâu crawl (default: 2)",
                        "default": 2
                    },
                    "concurrency": {
                        "type": "integer",
                        "description": "Số lượng requests đồng thời (default: 10)",
                        "default": 10
                    },
                    "scope": {
                        "type": "string",
                        "description": "Scope cho crawl",
                        "enum": ["subs", "folder", "domain", "any"],
                        "default": "folder"
                    },
                    "output_format": {
                        "type": "string",
                        "description": "Định dạng output: 'json' hoặc 'text'",
                        "enum": ["json", "text"],
                        "default": "json"
                    }
                },
                "required": ["file_path"]
            }
        ),
        Tool(
            name="katana_check_version",
            description="Kiểm tra phiên bản Katana đã cài đặt",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        )
    ]


@app.call_tool()
async def call_tool(name: str, arguments: Any) -> List[types.TextContent]:
    """Xử lý các tool calls"""
    
    if name == "katana_check_version":
        if not check_katana_installed():
            return [
                TextContent(
                    type="text",
                    text="❌ Katana chưa được cài đặt. Vui lòng cài đặt bằng lệnh:\ngo install github.com/projectdiscovery/katana/cmd/katana@latest"
                )
            ]
        
        try:
            result = subprocess.run(
                ["katana", "--version"],
                capture_output=True,
                text=True,
                timeout=5
            )
            version_info = result.stdout.strip() if result.returncode == 0 else result.stderr.strip()
            return [TextContent(type="text", text=f"✅ Katana version:\n{version_info}")]
        except Exception as e:
            return [TextContent(type="text", text=f"❌ Lỗi khi kiểm tra version: {str(e)}")]
    
    elif name == "katana_crawl":
        return await run_katana_crawl(arguments)
    
    elif name == "katana_crawl_from_file":
        return await run_katana_crawl_from_file(arguments)
    
    else:
        return [TextContent(type="text", text=f"❌ Tool không tồn tại: {name}")]


async def run_katana_crawl(arguments: Any) -> List[types.TextContent]:
    """Chạy Katana crawl với các tham số"""
    
    if not check_katana_installed():
        return [
            TextContent(
                type="text",
                text="❌ Katana chưa được cài đặt. Vui lòng cài đặt bằng lệnh:\ngo install github.com/projectdiscovery/katana/cmd/katana@latest"
            )
        ]
    
    # Xây dựng lệnh Katana
    cmd = ["katana"]
    
    # URL hoặc URLs
    temp_file = None
    if "url" in arguments and arguments["url"]:
        cmd.extend(["-u", arguments["url"]])
    elif "urls" in arguments and arguments["urls"]:
        # Tạo file tạm với danh sách URLs
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            for url in arguments["urls"]:
                f.write(f"{url}\n")
            temp_file = f.name
        cmd.extend(["-list", temp_file])
    else:
        return [TextContent(type="text", text="❌ Cần cung cấp 'url' hoặc 'urls'")]
    
    # Các tùy chọn
    if "depth" in arguments:
        cmd.extend(["-d", str(arguments["depth"])])
    
    if "concurrency" in arguments:
        cmd.extend(["-c", str(arguments["concurrency"])])
    
    if "scope" in arguments:
        scope_map = {
            "subs": "subs",
            "folder": "folder", 
            "domain": "domain",
            "any": "any"
        }
        cmd.extend(["-s", scope_map.get(arguments["scope"], "folder")])
    
    if arguments.get("headless", False):
        cmd.append("-headless")
    
    if arguments.get("js_crawl", False):
        cmd.append("-js-crawl")
    
    if "form_fill" in arguments and arguments["form_fill"]:
        cmd.extend(["-form-fill", arguments["form_fill"]])
    
    if arguments.get("store_response", False):
        cmd.append("-store-response")
        if "store_response_dir" in arguments and arguments["store_response_dir"]:
            cmd.extend(["-store-response-dir", arguments["store_response_dir"]])
    
    if "filter_status" in arguments and arguments["filter_status"]:
        cmd.extend(["-fc", arguments["filter_status"]])
    
    if "filter_regex" in arguments and arguments["filter_regex"]:
        cmd.extend(["-f", arguments["filter_regex"]])
    
    if "exclude_regex" in arguments and arguments["exclude_regex"]:
        cmd.extend(["-ef", arguments["exclude_regex"]])
    
    # Output format
    output_format = arguments.get("output_format", "json")
    if output_format == "json":
        cmd.append("-json")
    
    try:
        # Chạy Katana
        process = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        
        stdout, stderr = await asyncio.wait_for(process.communicate(), timeout=300)
        
        # Xóa file tạm nếu có
        if "urls" in arguments and arguments["urls"]:
            try:
                os.unlink(temp_file)
            except:
                pass
        
        if process.returncode != 0:
            error_msg = stderr.decode('utf-8', errors='ignore') if stderr else "Unknown error"
            return [
                TextContent(
                    type="text",
                    text=f"❌ Lỗi khi chạy Katana:\n{error_msg}\n\nCommand: {' '.join(cmd)}"
                )
            ]
        
        output = stdout.decode('utf-8', errors='ignore')
        
        # Parse JSON output nếu cần
        if output_format == "json" and output.strip():
            try:
                results = []
                for line in output.strip().split('\n'):
                    if line.strip():
                        results.append(json.loads(line))
                
                # Format kết quả
                formatted_output = f"✅ Crawl hoàn thành! Tìm thấy {len(results)} URLs/endpoints:\n\n"
                for i, result in enumerate(results[:50], 1):  # Giới hạn 50 kết quả đầu
                    formatted_output += f"{i}. {result.get('url', 'N/A')}\n"
                    if 'status_code' in result:
                        formatted_output += f"   Status: {result['status_code']}\n"
                    if 'title' in result:
                        formatted_output += f"   Title: {result['title']}\n"
                    formatted_output += "\n"
                
                if len(results) > 50:
                    formatted_output += f"... và {len(results) - 50} kết quả khác\n"
                
                # Thêm raw JSON cho phân tích chi tiết
                formatted_output += f"\n--- Raw JSON Output (first 10) ---\n"
                formatted_output += json.dumps(results[:10], indent=2, ensure_ascii=False)
                
                return [TextContent(type="text", text=formatted_output)]
            except json.JSONDecodeError:
                # Nếu không parse được JSON, trả về raw output
                return [TextContent(type="text", text=f"✅ Crawl hoàn thành:\n\n{output}")]
        
        return [TextContent(type="text", text=f"✅ Crawl hoàn thành:\n\n{output}")]
        
    except asyncio.TimeoutError:
        return [TextContent(type="text", text="❌ Timeout: Crawl mất quá nhiều thời gian (>5 phút)")]
    except Exception as e:
        return [TextContent(type="text", text=f"❌ Lỗi: {str(e)}")]


async def run_katana_crawl_from_file(arguments: Any) -> List[types.TextContent]:
    """Chạy Katana crawl từ file"""
    
    if not check_katana_installed():
        return [
            TextContent(
                type="text",
                text="❌ Katana chưa được cài đặt. Vui lòng cài đặt bằng lệnh:\ngo install github.com/projectdiscovery/katana/cmd/katana@latest"
            )
        ]
    
    file_path = arguments.get("file_path")
    if not file_path or not Path(file_path).exists():
        return [TextContent(type="text", text=f"❌ File không tồn tại: {file_path}")]
    
    cmd = ["katana", "-list", file_path]
    
    if "depth" in arguments:
        cmd.extend(["-d", str(arguments["depth"])])
    
    if "concurrency" in arguments:
        cmd.extend(["-c", str(arguments["concurrency"])])
    
    if "scope" in arguments:
        scope_map = {
            "subs": "subs",
            "folder": "folder",
            "domain": "domain", 
            "any": "any"
        }
        cmd.extend(["-s", scope_map.get(arguments["scope"], "folder")])
    
    output_format = arguments.get("output_format", "json")
    if output_format == "json":
        cmd.append("-json")
    
    try:
        process = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        
        stdout, stderr = await asyncio.wait_for(process.communicate(), timeout=300)
        
        if process.returncode != 0:
            error_msg = stderr.decode('utf-8', errors='ignore') if stderr else "Unknown error"
            return [
                TextContent(
                    type="text",
                    text=f"❌ Lỗi khi chạy Katana:\n{error_msg}"
                )
            ]
        
        output = stdout.decode('utf-8', errors='ignore')
        
        if output_format == "json" and output.strip():
            try:
                results = []
                for line in output.strip().split('\n'):
                    if line.strip():
                        results.append(json.loads(line))
                
                formatted_output = f"✅ Crawl hoàn thành từ file {file_path}! Tìm thấy {len(results)} URLs/endpoints:\n\n"
                for i, result in enumerate(results[:50], 1):
                    formatted_output += f"{i}. {result.get('url', 'N/A')}\n"
                    if 'status_code' in result:
                        formatted_output += f"   Status: {result['status_code']}\n"
                    formatted_output += "\n"
                
                if len(results) > 50:
                    formatted_output += f"... và {len(results) - 50} kết quả khác\n"
                
                return [TextContent(type="text", text=formatted_output)]
            except json.JSONDecodeError:
                return [TextContent(type="text", text=f"✅ Crawl hoàn thành:\n\n{output}")]
        
        return [TextContent(type="text", text=f"✅ Crawl hoàn thành:\n\n{output}")]
        
    except asyncio.TimeoutError:
        return [TextContent(type="text", text="❌ Timeout: Crawl mất quá nhiều thời gian")]
    except Exception as e:
        return [TextContent(type="text", text=f"❌ Lỗi: {str(e)}")]


async def main():
    """Main entry point"""
    async with stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            app.create_initialization_options()
        )


if __name__ == "__main__":
    asyncio.run(main())

