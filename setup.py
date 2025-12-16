#!/usr/bin/env python3
"""
Setup script for Katana MCP Server
"""

from setuptools import setup, find_packages

setup(
    name="katana-mcp-server",
    version="1.0.0",
    description="MCP Server for Katana web crawler",
    author="Your Name",
    py_modules=["katana_server"],
    install_requires=[
        "mcp>=1.0.0",
        "pydantic>=2.0.0",
    ],
    python_requires=">=3.10",
    entry_points={
        "console_scripts": [
            "katana-mcp-server=katana_server:main",
        ],
    },
)

