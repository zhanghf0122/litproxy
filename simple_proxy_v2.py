#!/usr/bin/env python3
"""
简单的 HTTP/HTTPS 代理转发服务器 (纯 TCP 版本)
不依赖 HTTP Server 框架，避免 socket 冲突
"""

import socket
import threading
import sys
import select

# ===== 配置区 =====
LOCAL_HOST = '0.0.0.0'  # 监听所有网卡，手机可访问
LOCAL_PORT = 8888       # 本地监听端口

# 上游代理配置
UPSTREAM_PROXY = '10.144.1.10'  # 改成你的代理地址
UPSTREAM_PORT = 8080            # 改成你的代理端口

# 是否需要上游代理认证
USE_AUTH = False
PROXY_USERNAME = 'username'
PROXY_PASSWORD = 'password'
# ==================

TIMEOUT = 30


def handle_client(client_socket, client_address):
    """处理单个客户端连接"""
    try:
        # 读取第一行请求
        request_line = b""
        while b"\r\n" not in request_line:
            chunk = client_socket.recv(1)
            if not chunk:
                return
            request_line += chunk
            if len(request_line) > 8192:  # 防止过长
                return
        
        request_line = request_line.decode('utf-8', errors='ignore').strip()
        print(f"[{client_address[0]}:{client_address[1]}] {request_line}")
        
        # 解析请求方法
        parts = request_line.split(' ')
        if len(parts) < 2:
            return
        
        method = parts[0]
        target = parts[1]
        
        # 读取所有请求头
        headers = b""
        while b"\r\n\r\n" not in headers:
            chunk = client_socket.recv(1)
            if not chunk:
                return
            headers += chunk
            if len(headers) > 65536:  # 防止过长
                return
        
        if method == 'CONNECT':
            # 处理 HTTPS (CONNECT)
            handle_connect(client_socket, client_address, target)
        else:
            # 处理 HTTP (GET/POST等)
            handle_http(client_socket, client_address, method, target, headers)
            
    except Exception as e:
        print(f"[{client_address[0]}] 错误: {type(e).__name__}: {e}")
    finally:
        try:
            client_socket.close()
        except:
            pass


def handle_connect(client_socket, client_address, target):
    """处理 HTTPS CONNECT 请求"""
    try:
        print(f"[CONNECT] {client_address[0]} -> {target}")
        
        # 连接到上游代理
        upstream = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        upstream.settimeout(TIMEOUT)
        upstream.connect((UPSTREAM_PROXY, UPSTREAM_PORT))
        
        # 发送 CONNECT 请求到上游代理
        connect_request = f"CONNECT {target} HTTP/1.1\r\n"
        connect_request += f"Host: {target}\r\n"
        
        if USE_AUTH:
            import base64
            credentials = base64.b64encode(
                f"{PROXY_USERNAME}:{PROXY_PASSWORD}".encode()
            ).decode()
            connect_request += f"Proxy-Authorization: Basic {credentials}\r\n"
        
        connect_request += "\r\n"
        upstream.sendall(connect_request.encode())
        
        # 读取上游代理响应
        response = b""
        while b"\r\n\r\n" not in response:
            chunk = upstream.recv(4096)
            if not chunk:
                break
            response += chunk
        
        response_line = response.split(b"\r\n")[0].decode('utf-8', errors='ignore')
        
        if b"200" not in response.split(b"\r\n")[0]:
            print(f"[CONNECT] 上游代理拒绝: {response_line}")
            client_socket.sendall(b"HTTP/1.1 502 Bad Gateway\r\n\r\n")
            upstream.close()
            return
        
        # 告诉客户端连接成功
        client_socket.sendall(b"HTTP/1.1 200 Connection Established\r\n\r\n")
        print(f"[CONNECT] 隧道建立: {target}")
        
        # 双向转发
        tunnel_traffic(client_socket, upstream, target)
        
    except Exception as e:
        print(f"[CONNECT] 错误: {type(e).__name__}: {e}")


def handle_http(client_socket, client_address, method, target, headers):
    """处理常规 HTTP 请求"""
    try:
        print(f"[HTTP] {client_address[0]} -> {method} {target}")
        
        # 连接到上游代理
        upstream = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        upstream.settimeout(TIMEOUT)
        upstream.connect((UPSTREAM_PROXY, UPSTREAM_PORT))
        
        # 转发请求行和头
        request = f"{method} {target} HTTP/1.1\r\n".encode()
        request += headers
        
        if USE_AUTH:
            import base64
            credentials = base64.b64encode(
                f"{PROXY_USERNAME}:{PROXY_PASSWORD}".encode()
            ).decode()
            # 这里应该插入到headers中，但简化处理
            pass
        
        upstream.sendall(request)
        
        # 转发响应
        while True:
            data = upstream.recv(8192)
            if not data:
                break
            client_socket.sendall(data)
        
        upstream.close()
        print(f"[HTTP] 完成: {method} {target}")
        
    except Exception as e:
        print(f"[HTTP] 错误: {type(e).__name__}: {e}")


def tunnel_traffic(client, server, target):
    """双向转发流量"""
    total_sent = 0
    total_received = 0
    
    def forward(source, destination, direction):
        nonlocal total_sent, total_received
        try:
            while True:
                data = source.recv(8192)
                if not data:
                    break
                destination.sendall(data)
                if direction == "send":
                    total_sent += len(data)
                else:
                    total_received += len(data)
        except:
            pass
        finally:
            try:
                source.shutdown(socket.SHUT_RD)
            except:
                pass
            try:
                destination.shutdown(socket.SHUT_WR)
            except:
                pass
    
    # 创建两个线程进行双向转发
    client_to_server = threading.Thread(target=forward, args=(client, server, "send"))
    server_to_client = threading.Thread(target=forward, args=(server, client, "recv"))
    
    client_to_server.daemon = True    
    server_to_client.daemon = True
    
    client_to_server.start()
    server_to_client.start()
    
    client_to_server.join(timeout=TIMEOUT)
    server_to_client.join(timeout=TIMEOUT)
    
    print(f"[TUNNEL] {target} 完成: ↑{total_sent} ↓{total_received} 字节")


def get_local_ip():
    """获取本机局域网 IP"""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return "127.0.0.1"


def test_upstream_proxy():
    """测试上游代理连接"""
    print("\n正在测试上游代理连接...")
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(5)
        sock.connect((UPSTREAM_PROXY, UPSTREAM_PORT))
        sock.close()
        print(f"✓ 上游代理连接成功: {UPSTREAM_PROXY}:{UPSTREAM_PORT}\n")
        return True
    except Exception as e:
        print(f"✗ 上游代理连接失败: {e}")
        print(f"  请确认:")
        print(f"  1. 上游代理已经启动")
        print(f"  2. 代理地址和端口配置正确: {UPSTREAM_PROXY}:{UPSTREAM_PORT}")
        print(f"  3. 网络连接正常\n")
        return False


def main():
    print("=" * 60)
    print("简单代理转发服务器 (纯TCP版本)")
    print("=" * 60)
    print(f"监听地址: {LOCAL_HOST}:{LOCAL_PORT}")
    print(f"上游代理: {UPSTREAM_PROXY}:{UPSTREAM_PORT}")
    print(f"本机 IP: {get_local_ip()}")
    print()
    print("手机配置:")
    print(f"  代理类型: HTTP")
    print(f"  代理地址: {get_local_ip()}")
    print(f"  代理端口: {LOCAL_PORT}")
    print("=" * 60)
    
    # 测试上游代理
    if not test_upstream_proxy():
        response = input("上游代理连接失败，是否继续启动? (y/n): ")
        if response.lower() != 'y':
            print("已取消启动")
            sys.exit(1)
    
    # 创建监听socket
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((LOCAL_HOST, LOCAL_PORT))
    server.listen(100)
    
    print(f"✓ 代理服务器已启动，等待连接...")
    print(f"✓ 按 Ctrl+C 停止服务器")
    print()
    
    try:
        while True:
            client_socket, client_address = server.accept()
            # 为每个连接创建新线程
            client_thread = threading.Thread(
                target=handle_client,
                args=(client_socket, client_address)
            )
            client_thread.daemon = True
            client_thread.start()
    except KeyboardInterrupt:
        print("\n✓ 服务器已停止")
    finally:
        server.close()


if __name__ == '__main__':
    main()
