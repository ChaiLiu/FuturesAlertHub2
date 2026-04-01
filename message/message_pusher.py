# -*- coding: utf-8 -*-
"""
消息推送模块
通过subprocess调用OpenClaw CLI发送消息
"""
import subprocess
import time
import queue
import threading
from datetime import datetime
from typing import Dict, Optional
from config.settings import Settings


class MessagePusher:
    """消息推送器"""

    def __init__(self):
        self.message_queue = queue.Queue(maxsize=100)
        self.running = False
        self.thread: Optional[threading.Thread] = None
        self.failed_messages = []

    def start(self):
        """启动推送线程"""
        if self.running:
            return

        self.running = True
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()
        print(f"[{datetime.now()}] 消息推送器已启动")

    def stop(self):
        """停止推送线程"""
        self.running = False
        if self.thread:
            self.thread.join(timeout=5)
        print(f"[{datetime.now()}] 消息推送器已停止")

    def push(self, message: Dict) -> bool:
        """
        推送消息（异步）

        Args:
            message: 消息字典，需包含 msg_title 和 msg_content

        Returns:
            是否成功加入队列
        """
        try:
            self.message_queue.put_nowait(message)
            return True
        except queue.Full:
            print(f"[{datetime.now()}] 消息队列已满，丢弃消息")
            return False

    def push_sync(self, message: Dict) -> bool:
        """
        同步推送消息

        Args:
            message: 消息字典

        Returns:
            是否推送成功
        """
        return self._send_message(message)

    def _run(self):
        """推送循环"""
        while self.running:
            try:
                message = self.message_queue.get(timeout=1)
                success = self._send_with_retry(message)
                if not success:
                    self.failed_messages.append(message)
            except queue.Empty:
                continue
            except Exception as e:
                print(f"[{datetime.now()}] 推送异常: {e}")

    def _send_with_retry(self, message: Dict, max_retry: int = Settings.OPENCLAW_MAX_RETRY) -> bool:
        """带重试的发送"""
        for i in range(max_retry):
            if self._send_message(message):
                return True

            wait_time = 2 * (i + 1)
            print(f"[{datetime.now()}] 推送失败，{wait_time}秒后重试 ({i+1}/{max_retry})")
            time.sleep(wait_time)

        return False

    def _send_message(self, message: Dict) -> bool:
        """发送消息"""
        try:
            title = message.get('msg_title', '')
            content = message.get('msg_content', '')
            full_message = f"{title}\n\n{content}" if title else content

            full_message = self._escape_message(full_message)

            cmd = (
                f'cd /d {Settings.OPENCLAW_DIR} && '
                f'npx openclaw message send '
                f'--channel {Settings.OPENCLAW_CHANNEL} '
                f'--target {Settings.OPENCLAW_TARGET_ID} '
                f'--message "{full_message}"'
            )

            result = subprocess.run(
                cmd,
                shell=True,
                capture_output=True,
                text=True,
                timeout=Settings.OPENCLAW_TIMEOUT,
                encoding='utf-8',
                errors='replace'
            )

            if result.returncode == 0:
                print(f"[{datetime.now()}] 消息推送成功: {message.get('msg_type', 'unknown')}")
                return True
            else:
                print(f"[{datetime.now()}] 消息推送失败: {result.stderr}")
                return False

        except subprocess.TimeoutExpired:
            print(f"[{datetime.now()}] 消息推送超时")
            return False
        except Exception as e:
            print(f"[{datetime.now()}] 消息推送异常: {e}")
            return False

    def _escape_message(self, message: str) -> str:
        """转义消息中的特殊字符"""
        message = message.replace('"', '\\"')
        message = message.replace('`', '\\`')
        message = message.replace('$', '\\$')
        return message

    def get_failed_messages(self) -> list:
        """获取失败的消息列表"""
        return self.failed_messages.copy()

    def clear_failed_messages(self):
        """清空失败消息列表"""
        self.failed_messages = []