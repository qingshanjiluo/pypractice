#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
游戏存档编辑器 v2.0
功能：
1. 自动检测常见加密/压缩方式
2. 支持偏移量定位和特征码搜索
3. 数据修改自动回写
4. 安全更新系统
"""

import os
import sys
import json
import struct
import base64
import zlib
import hashlib
import requests
from pathlib import Path
from Crypto.Cipher import AES, DES
from collections import defaultdict
from typing import Union, Optional, Dict, Any

# ======================== 常量定义 ========================
DEFAULT_CONFIG = {
    "version": "2.0",
    "game_db": "games/",
    "backup_dir": "backups/",
    "update_url": "https://your-update-server.com/check_update"
}

SUPPORTED_ENCRYPTIONS = {
    'base64': lambda d: base64.b64decode(d),
    'zlib': lambda d: zlib.decompress(d),
    'xor': lambda d, k: bytes([b ^ k[0] for b in d]),
    'aes': lambda d, k: AES.new(k, AES.MODE_ECB).decrypt(d),
    'des': lambda d, k: DES.new(k, DES.MODE_ECB).decrypt(d)
}

# ======================== 核心类 ========================
class SaveEditor:
    def __init__(self):
        self._init_dirs()
        self.current_game = None
        self.crypto_info = {}
        
    def _init_dirs(self):
        """初始化必要目录"""
        Path(DEFAULT_CONFIG['game_db']).mkdir(exist_ok=True)
        Path(DEFAULT_CONFIG['backup_dir']).mkdir(exist_ok=True)

    def load_game_config(self, game_name: str) -> bool:
        """加载游戏配置文件"""
        config_file = Path(f"{DEFAULT_CONFIG['game_db']}{game_name}.json")
        if not config_file.exists():
            raise FileNotFoundError(f"未找到游戏配置: {game_name}")
        
        with open(config_file) as f:
            self.current_game = json.load(f)
        return True

    def detect_encryption(self, data: bytes) -> Dict[str, Any]:
        """多层加密检测"""
        result = {'type': 'raw', 'data': data, 'key': None}
        
        for name, decryptor in SUPPORTED_ENCRYPTIONS.items():
            try:
                if name in ['base64', 'zlib']:
                    decrypted = decryptor(result['data'])
                    if decrypted != result['data']:
                        result.update({'type': name, 'data': decrypted})
                elif name == 'xor':
                    key = self._detect_xor_key(result['data'])
                    if key:
                        result.update({
                            'type': name,
                            'data': decryptor(result['data'], key),
                            'key': key
                        })
                else:  # AES/DES
                    for key in self._generate_common_keys():
                        try:
                            decrypted = decryptor(result['data'], key)
                            if self._is_valid_data(decrypted):
                                result.update({
                                    'type': name,
                                    'data': decrypted,
                                    'key': key
                                })
                                break
                        except:
                            continue
            except:
                continue
                
        self.crypto_info = result
        return result

    def _detect_xor_key(self, data: bytes) -> Optional[bytes]:
        """通过频率分析检测XOR密钥"""
        freq = defaultdict(int)
        for b in data[:1000]:
            freq[b] += 1
        most_common = max(freq.items(), key=lambda x: x[1])[0]
        return bytes([most_common ^ 0x20])  # 假设空格最常见

    def _generate_common_keys(self):
        """生成常见密钥组合"""
        common_words = [b'password', b'secret', b'key', b'12345678']
        for word in common_words:
            yield word.ljust(16, b'\0')[:16]  # AES-128
            yield word.ljust(8, b'\0')[:8]    # DES

    def _is_valid_data(self, data: bytes) -> bool:
        """验证解密数据有效性"""
        return len(data) > 0 and any(32 <= b < 127 for b in data[:100])

    def find_value(self, field_name: str) -> Union[int, float, str]:
        """查找存档中的特定值"""
        if not self.current_game:
            raise ValueError("未加载游戏配置")
            
        field = self.current_game['fields'].get(field_name)
        if not field:
            raise KeyError(f"未定义的字段: {field_name}")
            
        if 'offset' in field:
            offset = int(field['offset'], 16 if '0x' in field['offset'] else 10)
            return struct.unpack_from(field['format'], self.crypto_info['data'], offset)[0]
        else:
            pattern = field['pattern'].encode('utf-8')
            pos = self.crypto_info['data'].find(pattern)
            if pos == -1:
                raise ValueError("未找到特征码")
            return struct.unpack_from(field['format'], self.crypto_info['data'], pos + len(pattern))[0]

    def modify_value(self, field_name: str, new_value: Any) -> bytes:
        """修改存档数据"""
        if not self.current_game:
            raise ValueError("未加载游戏配置")
            
        field = self.current_game['fields'].get(field_name)
        if not field:
            raise KeyError(f"未定义的字段: {field_name}")
            
        data = bytearray(self.crypto_info['data'])
        
        if 'offset' in field:
            offset = int(field['offset'], 16 if '0x' in field['offset'] else 10)
            struct.pack_into(field['format'], data, offset, new_value)
        else:
            pattern = field['pattern'].encode('utf-8')
            pos = data.find(pattern)
            if pos == -1:
                raise ValueError("未找到特征码")
            struct.pack_into(field['format'], data, pos + len(pattern), new_value)
        
        # 更新解密数据
        self.crypto_info['data'] = bytes(data)
        return self._reencrypt_data()

    def _reencrypt_data(self) -> bytes:
        """重新加密数据"""
        if self.crypto_info['type'] == 'raw':
            return self.crypto_info['data']
            
        encryptor = SUPPORTED_ENCRYPTIONS.get(self.crypto_info['type'])
        if not encryptor:
            raise ValueError(f"不支持的加密类型: {self.crypto_info['type']}")
            
        if self.crypto_info['type'] in ['base64', 'zlib']:
            return encryptor(self.crypto_info['data'])
        else:
            return encryptor(self.crypto_info['data'], self.crypto_info['key'])

    def backup_file(self, file_path: str) -> str:
        """创建备份文件"""
        backup_path = Path(DEFAULT_CONFIG['backup_dir']) / f"{Path(file_path).stem}_bak{Path(file_path).suffix}"
        with open(file_path, 'rb') as src, open(backup_path, 'wb') as dst:
            dst.write(src.read())
        return str(backup_path)

    def write_file(self, file_path: str, data: bytes) -> None:
        """安全写入文件"""
        temp_path = f"{file_path}.tmp"
        with open(temp_path, 'wb') as f:
            f.write(data)
        os.replace(temp_path, file_path)

# ======================== 更新系统 ========================
class UpdateManager:
    @staticmethod
    def check_update(current_version: str) -> Optional[Dict]:
        try:
            resp = requests.get(
                DEFAULT_CONFIG['update_url'],
                params={'version': current_version},
                timeout=5
            ).json()
            if resp['version'] > current_version:
                return resp
        except:
            return None

    @staticmethod
    def apply_update(update_info: Dict) -> bool:
        try:
            # 下载更新包
            update_data = requests.get(update_info['url']).content
            
            # 验证哈希
            if hashlib.sha256(update_data).hexdigest() != update_info['sha256']:
                raise ValueError("哈希校验失败")
                
            # 写入更新
            with open(__file__, 'wb') as f:
                f.write(update_data)
                
            return True
        except:
            return False

# ======================== 用户界面 ========================
def show_menu():
    print("\n==== 游戏存档编辑器 ====")
    print("1. 加载存档文件")
    print("2. 查看字段值")
    print("3. 修改字段值")
    print("4. 检查更新")
    print("0. 退出")

def main():
    editor = SaveEditor()
    current_file = None
    
    # 检查更新
    if len(sys.argv) > 1 and sys.argv[1] == "--update":
        if update_info := UpdateManager.check_update(DEFAULT_CONFIG['version']):
            print(f"发现新版本: {update_info['version']}")
            if UpdateManager.apply_update(update_info):
                print("更新成功，请重新运行程序")
                return
        else:
            print("当前已是最新版本")
        return
    
    while True:
        show_menu()
        choice = input("请选择操作: ").strip()
        
        if choice == '0':
            break
            
        elif choice == '1':
            file_path = input("存档文件路径: ").strip()
            if not Path(file_path).exists():
                print("文件不存在")
                continue
                
            game_name = input("游戏名称(对应配置文件名): ").strip()
            try:
                editor.load_game_config(game_name)
                with open(file_path, 'rb') as f:
                    data = f.read()
                enc_info = editor.detect_encryption(data)
                print(f"检测到加密: {enc_info['type']}")
                current_file = file_path
                editor.backup_file(file_path)
            except Exception as e:
                print(f"错误: {e}")
                
        elif choice == '2' and current_file:
            field = input("要查看的字段名: ").strip()
            try:
                value = editor.find_value(field)
                print(f"{field} = {value}")
            except Exception as e:
                print(f"错误: {e}")
                
        elif choice == '3' and current_file:
            field = input("要修改的字段名: ").strip()
            new_value = input(f"新的{field}值: ").strip()
            try:
                # 类型转换
                field_info = editor.current_game['fields'][field]
                if 'i' in field_info['format'].lower():
                    new_value = int(new_value)
                elif 'f' in field_info['format']:
                    new_value = float(new_value)
                    
                encrypted_data = editor.modify_value(field, new_value)
                editor.write_file(current_file, encrypted_data)
                print("修改成功！")
            except Exception as e:
                print(f"错误: {e}")
                
        elif choice == '4':
            if update_info := UpdateManager.check_update(DEFAULT_CONFIG['version']):
                print(f"发现新版本: {update_info['version']}")
                if input("是否立即更新？(y/n): ").lower() == 'y':
                    if UpdateManager.apply_update(update_info):
                        print("更新成功，请重新运行程序")
                        return
            else:
                print("当前已是最新版本")
                
        else:
            print("无效选择或未加载文件")

if __name__ == "__main__":
    main()
