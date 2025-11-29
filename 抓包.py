from mitmproxy import http, options
from mitmproxy.tools.dump import DumpMaster
import json
from urllib.parse import urlparse
import asyncio  # 新增异步模块

class SnifferAddon:
    def __init__(self, target_url):
        self.target_url = target_url
        self.target_domain = urlparse(target_url).netloc
        self.captured_data = []

    def request(self, flow: http.HTTPFlow):
        if self.target_domain in flow.request.pretty_url:
            entry = {
                "type": "request",
                "method": flow.request.method,
                "url": flow.request.pretty_url,
                "headers": dict(flow.request.headers),
                "timestamp": flow.request.timestamp_start,
                "content": flow.request.content.decode("utf-8", errors="replace")
            }
            self.captured_data.append(entry)
            print(f"捕获请求: {flow.request.method} {flow.request.url}")

    def response(self, flow: http.HTTPFlow):
        if self.target_domain in flow.request.pretty_url:
            entry = {
                "type": "response",
                "status_code": flow.response.status_code,
                "headers": dict(flow.response.headers),
                "timestamp": flow.response.timestamp_start,
                "content": flow.response.content.decode("utf-8", errors="replace")
            }
            self.captured_data.append(entry)
            print(f"捕获响应: {flow.response.status_code} {flow.request.url}")

    def save_to_file(self, filename="traffic.json"):
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(self.captured_data, f, indent=2)
        print(f"抓包数据已保存到 {filename}")

async def start_sniffer(target_url):  # 改为异步函数
    opts = options.Options(
        listen_host='0.0.0.0',
        listen_port=8080,
        ssl_insecure=True
    )
    
    addon = SnifferAddon(target_url)
    
    # 显式创建事件循环
    loop = asyncio.get_event_loop()
    master = DumpMaster(opts, with_termlog=False)
    master.addons.add(addon)
    
    try:
        print(f"抓包代理已启动，正在监听 {target_url} 的流量...")
        print("请配置浏览器使用代理 127.0.0.1:8080")
        await master.run()  # 异步运行
    except KeyboardInterrupt:
        addon.save_to_file()
        print("\n抓包已停止")

if __name__ == "__main__":
    target = input("请输入要抓包的目标URL（例如 https://example.com）: ")
    
    # 启动异步事件循环
    try:
        asyncio.run(start_sniffer(target))  # 使用asyncio.run启动
    except KeyboardInterrupt:
        print("\n程序已终止")
