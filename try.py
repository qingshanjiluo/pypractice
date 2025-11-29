// ==UserScript==
// @name         网页自动挂机助手
// @namespace    http://tampermonkey.net/
// @version      1.5
// @description  自动刷新网页 + 快捷操作按钮 + 日志控制台（防挂机检测）
// @author       YourName
// @match        *://*/*  // 匹配所有网站，按需修改（例如 *://example.com/*）
// @grant        none
// @run-at       document-idle
// ==/UserScript==

(function() {
    'use strict';

    // ================ 配置区域 ================ 
    const CONFIG = {
        refreshInterval: 130,      // 刷新间隔（秒），设为0关闭刷新
        enableControlPanel: true,  // 是否显示控制面板
        randomDelay: true,         // 操作随机延迟（防检测）
        debugMode: false           // 调试日志开关
    };

    // ================ 核心功能 ================
    // 1. 自动刷新网页（防挂机超时）
    if (CONFIG.refreshInterval > 0) {
        const refreshTime = CONFIG.randomDelay 
            ? CONFIG.refreshInterval * 1000 + Math.random() * 5000 
            : CONFIG.refreshInterval * 1000;

        console.log(`[挂机助手] ${refreshTime/1000}秒后刷新页面`);
        setTimeout(() => {
            location.reload();
            log("页面自动刷新触发");
        }, refreshTime);
    }

    // 2. 添加控制面板
    if (CONFIG.enableControlPanel) {
        const panelHTML = `
            <div id="custom-hud" style="
                position: fixed;
                top: 20px;
                right: 20px;
                background: rgba(0,0,0,0.7);
                color: white;
                padding: 15px;
                border-radius: 10px;
                z-index: 9999;
                font-family: Arial, sans-serif;
                box-shadow: 0 0 10px rgba(0,0,0,0.5);
            ">
                <h3 style="margin-top:0;color:#4fc3f7;">网页挂机助手</h3>
                <div>
                    <button id="btn-refresh" style="padding:8px 12px;background:#2196F3;color:white;border:none;border-radius:4px;cursor:pointer;">立即刷新</button>
                    <button id="btn-redirect" style="padding:8px 12px;background:#9C27B0;color:white;border:none;border-radius:4px;cursor:pointer;margin-left:8px;">跳转B站</button>
                </div>
                <div id="custom-log" style="margin-top:10px;max-height:100px;overflow-y:auto;font-size:12px;"></div>
            </div>
        `;

        document.body.insertAdjacentHTML('beforeend', panelHTML);

        // 按钮功能绑定
        document.getElementById('btn-refresh').addEventListener('click', () => {
            location.reload();
            log("手动触发刷新");
        });

        document.getElementById('btn-redirect').addEventListener('click', () => {
            window.open('https://www.bilibili.com');
            log("跳转至B站");
        });
    }

    // ================ 工具函数 ================
    function log(message) {
        if (!CONFIG.debugMode) return;
        
        const timestamp = new Date().toLocaleTimeString();
        const logEntry = `[${timestamp}] ${message}`;
        
        // 写入控制台
        console.log(`%c[挂机助手] ${message}`, 'color: #4fc3f7;');
        
        // 写入面板日志
        if (CONFIG.enableControlPanel) {
            const logBox = document.getElementById('custom-log');
            if (logBox) {
                logBox.innerHTML += `<div>${logEntry}</div>`;
                logBox.scrollTop = logBox.scrollHeight; // 自动滚动到底部
            }
        }
    }

    // ================ 初始化日志 ================
    log("脚本已启动");
    log(`刷新间隔: ${CONFIG.refreshInterval}秒`);
    log(`随机延迟: ${CONFIG.randomDelay ? "开启" : "关闭"}`);

})();
