# Simple Proxy V2

> 🚀 轻量级 HTTP/HTTPS 代理转发服务器 - 让你的移动设备轻松共享电脑代理

[![Python Version](https://img.shields.io/badge/python-3.6%2B-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey.svg)](https://github.com)

## 📖 简介

Simple Proxy V2 是一个基于纯 TCP Socket 实现的 HTTP/HTTPS 代理转发服务器。它可以将你的电脑作为代理中继，让手机、平板等移动设备通过电脑的上游代理（如公司代理）访问互联网。

**适用场景：**
- 🏢 公司内网需要通过代理上网，手机也想使用公司网络
- 📱 多个设备共享一台电脑的代理配置
- 🔄 需要在局域网内搭建简单的代理中继服务

## ✨ 核心特性

- ✅ **双协议支持** - 同时支持 HTTP 和 HTTPS（CONNECT 隧道）
- ✅ **上游代理集成** - 无缝对接现有代理服务器
- ✅ **代理认证** - 支持 Basic Authentication
- ✅ **并发处理** - 多线程架构，支持多设备同时使用
- ✅ **流量统计** - 实时显示上传/下载字节数
- ✅ **零依赖** - 仅使用 Python 标准库，无需安装第三方包
- ✅ **跨平台** - 支持 Windows、Linux、macOS

## 🚀 快速开始

### 环境要求

- Python 3.6 或更高版本
- 能够访问上游代理服务器的网络环境

### 安装

```bash
# 克隆仓库
git clone https://github.com/yourusername/simple-proxy-v2.git
cd simple-proxy-v2

# 或直接下载单个文件
wget https://raw.githubusercontent.com/yourusername/simple-proxy-v2/main/simple_proxy_v2.py
```

### 配置

编辑 `simple_proxy_v2.py` 文件顶部的配置区域：

```python
# ===== 配置区 =====
LOCAL_HOST = '0.0.0.0'  # 监听所有网卡
LOCAL_PORT = 8888       # 本地监听端口

# 上游代理配置（必须修改）
UPSTREAM_PROXY = '10.144.1.10'  # 改成你的代理地址
UPSTREAM_PORT = 8080            # 改成你的代理端口

# 代理认证（如需要）
USE_AUTH = False
PROXY_USERNAME = 'your_username'
PROXY_PASSWORD = 'your_password'
# ==================
```

### 运行

```bash
python simple_proxy_v2.py
```

成功启动后会看到：

```
============================================================
简单代理转发服务器 (纯TCP版本)
============================================================
监听地址: 0.0.0.0:8888
上游代理: 10.144.1.10:8080
本机 IP: 192.168.1.100

手机配置:
  代理类型: HTTP
  代理地址: 192.168.1.100
  代理端口: 8888
============================================================
✓ 上游代理连接成功
✓ 代理服务器已启动，等待连接...
```

## 📱 客户端配置

### iOS/iPadOS

1. 设置 → Wi-Fi → 点击已连接网络右侧的 ⓘ
2. 滚动到底部 → 配置代理 → 手动
3. 填入服务器和端口
4. 存储

### Android

1. 设置 → WLAN → 长按已连接的网络
2. 修改网络 → 高级选项 → 代理 → 手动
3. 填入主机名和端口
4. 保存

### Windows

1. 设置 → 网络和 Internet → 代理 → 手动设置代理
2. 填入地址和端口
3. 保存

### macOS

1. 系统偏好设置 → 网络 → 高级 → 代理
2. 勾选 HTTP 和 HTTPS 代理
3. 填入服务器和端口
4. 好

## 🏗️ 工作原理

```
┌──────────┐         ┌─────────────────┐         ┌──────────┐         ┌──────────┐
│  客户端  │ ◄─────► │  simple_proxy   │ ◄─────► │ 上游代理 │ ◄─────► │  互联网  │
│ (手机等) │  HTTP/  │   (本机:8888)   │  HTTP/  │ (公司等) │         │          │
│          │  HTTPS  │                 │  HTTPS  │          │         │          │
└──────────┘         └─────────────────┘         └──────────┘         └──────────┘
```

### HTTP 请求流程

1. 客户端发送 HTTP 请求到本地代理
2. 本地代理解析请求并连接上游代理
3. 转发请求到上游代理
4. 接收响应并转发回客户端

### HTTPS 隧道流程

1. 客户端发送 CONNECT 请求
2. 本地代理与上游代理建立 CONNECT 隧道
3. 返回 200 Connection Established
4. 建立双向加密隧道，实时转发数据

## 📊 日志示例

```
[192.168.1.50:12345] CONNECT www.google.com:443 HTTP/1.1
[CONNECT] 192.168.1.50 -> www.google.com:443
[CONNECT] 隧道建立: www.google.com:443
[TUNNEL] www.google.com:443 完成: ↑1234 ↓5678 字节
```

## 🔧 高级配置

### 超时设置

```python
TIMEOUT = 30  # 连接超时时间（秒）
```

### 多网卡环境

如果你的电脑有多个网卡，可以指定监听特定 IP：

```python
LOCAL_HOST = '192.168.1.100'  # 只监听指定网卡
```

### 上游代理认证

如果上游代理需要认证：

```python
USE_AUTH = True
PROXY_USERNAME = 'your_username'
PROXY_PASSWORD = 'your_password'
```

## ❗ 故障排查

### 问题1: 上游代理连接失败

```
✗ 上游代理连接失败: [Errno 10061] No connection could be made
```

**解决方案：**
- 检查 `UPSTREAM_PROXY` 和 `UPSTREAM_PORT` 配置是否正确
- 确认上游代理服务正在运行
- 测试网络连通性：`ping <上游代理IP>`

### 问题2: 客户端无法连接

**检查清单：**
- [ ] 客户端和电脑在同一局域网
- [ ] 防火墙允许 8888 端口
- [ ] 客户端代理配置正确（IP 和端口）

### 问题3: 407 认证错误

```
[CONNECT] 上游代理拒绝: HTTP/1.1 407 Proxy Authentication Required
```

**解决方案：**
- 设置 `USE_AUTH = True`
- 配置正确的用户名和密码

### 问题4: 端口被占用

```
OSError: [WinError 10048] 通常每个套接字地址只允许使用一次
```

**解决方案：**
- 修改 `LOCAL_PORT` 为其他端口（如 8889）
- 或停止占用该端口的其他程序

## 🔒 安全建议

⚠️ **重要安全提示：**

1. **仅限内网使用** - 不要将此代理暴露到公网
2. **密码保护** - 如果启用认证，注意代码中的密码是明文存储的
3. **监控使用** - 定期检查代理日志，防止滥用
4. **防火墙配置** - 仅允许信任的设备访问

## 📝 技术细节

### 架构特点

- **纯 Socket 实现** - 不依赖 HTTP 服务器框架
- **多线程模型** - 每个连接独立处理
- **双向转发** - HTTPS 隧道使用两个线程实时转发

### 性能说明

- **并发连接数** - 理论无限制，实际受限于系统资源
- **适用规模** - 适合小规模（10 设备以内）使用
- **CPU 占用** - 低（主要是 I/O 操作）
- **内存占用** - 每个连接约 1-2MB

### 限制

- Python GIL 限制，不适合高并发生产环境
- 单进程单机部署，无负载均衡
- 不支持代理链

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

### 开发指南

```bash
# 克隆仓库
git clone https://github.com/yourusername/simple-proxy-v2.git

# 运行测试
python simple_proxy_v2.py

# 提交前检查
# - 代码格式符合 PEP 8
# - 添加必要的注释
# - 测试功能正常
```

## 📄 License

MIT License - 详见 [LICENSE](LICENSE) 文件

## 🙏 致谢

感谢所有使用和反馈的用户！

## 📞 联系方式

- 提交 Issue: [GitHub Issues](https://github.com/yourusername/simple-proxy-v2/issues)
- 邮件联系: your.email@example.com

---

**⭐ 如果这个项目对你有帮助，请给个 Star！**

---

<div align="center">
  Made with ❤️ by [Your Name]
</div>
