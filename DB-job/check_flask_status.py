# check_flask_status.py
import socket
import sys
import os


def check_port(
        host='127.0.0.1',
        port=5000):
    """检查端口是否被 Flask 监听"""
    print(
        "检查 Flask 服务器状态")
    print("=" * 60)

    try:
        # 创建 socket
        sock = socket.socket(
            socket.AF_INET,
            socket.SOCK_STREAM)
        sock.settimeout(2)

        # 尝试连接
        result = sock.connect_ex(
            (host, port))

        if result == 0:
            print(
                f"✅ 端口 {port} 正在被 Flask 监听")

            # 尝试发送一个简单的 HTTP 请求
            try:
                sock.send(
                    b"GET / HTTP/1.1\r\nHost: 127.0.0.1\r\n\r\n")
                response = sock.recv(
                    1024)
                print(
                    f"Flask 响应: {response.decode('utf-8', errors='ignore')[:200]}")
            except:
                print(
                    "⚠️  端口已开放，但无法获取响应")
        else:
            print(
                f"❌ 端口 {port} 没有被 Flask 监听")
            print(
                f"  可能的原因：")
            print(
                f"  1. Flask 应用没有运行")
            print(
                f"  2. Flask 运行在其他端口")
            print(
                f"  3. 防火墙阻止了连接")

        sock.close()

    except Exception as e:
        print(
            f"❌ 检查端口时出错: {e}")

    return result == 0


def check_alternative_ports():
    """检查 Flask 是否运行在其他端口"""
    print(
        "\n检查 Flask 可能运行的其他端口...")

    common_ports = [5000,
                    5001,
                    5002,
                    3000,
                    8080,
                    8000,
                    5050]

    for port in common_ports:
        try:
            sock = socket.socket(
                socket.AF_INET,
                socket.SOCK_STREAM)
            sock.settimeout(1)
            result = sock.connect_ex(
                ('127.0.0.1',
                 port))

            if result == 0:
                print(
                    f"✅ 发现服务运行在端口 {port}")

                # 尝试获取 Flask 响应
                sock.send(
                    b"GET / HTTP/1.1\r\nHost: 127.0.0.1\r\n\r\n")
                response = sock.recv(
                    1024).decode(
                    'utf-8',
                    errors='ignore')

                if 'Flask' in response or 'AIGC' in response:
                    print(
                        f"  可能是 Flask 应用!")
                else:
                    print(
                        f"  可能是其他服务")

                print(
                    f"  响应开头: {response[:100]}")

            sock.close()

        except:
            pass


def check_network():
    """检查网络配置"""
    print("\n检查网络配置...")

    # 检查 hosts 文件
    hosts_file = r'C:\Windows\System32\drivers\etc\hosts' if os.name == 'nt' else '/etc/hosts'
    try:
        with open(hosts_file,
                  'r') as f:
            content = f.read()
            if '127.0.0.1' in content:
                print(
                    "✅ hosts 文件配置正常")
            else:
                print(
                    "⚠️  hosts 文件中没有找到 127.0.0.1 配置")
    except Exception as e:
        print(
            f"❌ 无法读取 hosts 文件: {e}")

    # 检查网络接口
    try:
        import netifaces
        interfaces = netifaces.interfaces()
        print(
            f"网络接口: {interfaces}")
    except ImportError:
        print(
            "安装 netifaces: pip install netifaces")


if __name__ == "__main__":
    if not check_port():
        check_alternative_ports()
    check_network()