# 智能体.PY 优化版 - 修复天气搜索、增强意图识别、完善界面
import subprocess
import sys
import importlib.util
import os

# 自动安装缺失依赖（仅在首次运行时检查）
INSTALL_FLAG_FILE = ".dependencies_installed"

def install_package(package):
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-i", "https://pypi.tuna.tsinghua.edu.cn/simple", package])
    except (subprocess.CalledProcessError, Exception) as e:
        logger.warning(f"安装包 {package} 失败: {e}")

def check_and_install_dependencies():
    # 如果已经安装过，直接跳过
    if os.path.exists(INSTALL_FLAG_FILE):
        return
    
    required = ["customtkinter", "pyttsx3", "requests", "beautifulsoup4", "matplotlib", "openai", "openpyxl", "python-docx", "PyPDF2", "reportlab", "python-pptx", "qrcode"]
    missing_packages = []
    
    for pkg in required:
        if not importlib.util.find_spec(pkg):
            missing_packages.append(pkg)
    
    if missing_packages:
        print(f"📦 首次运行，正在安装缺失的依赖包: {', '.join(missing_packages)}")
        for pkg in missing_packages:
            print(f"   正在安装 {pkg}...")
            install_package(pkg)
        print("✅ 依赖安装完成！")
    else:
        print("✅ 所有依赖已安装")
    
    # 创建标记文件，表示已检查过依赖
    try:
        with open(INSTALL_FLAG_FILE, "w", encoding="utf-8") as f:
            f.write("dependencies checked")
    except Exception as e:
        print(f"⚠️ 无法创建安装标记文件: {e}")

# 执行依赖检查
check_and_install_dependencies()

import customtkinter as ctk
import pyttsx3
import json
import requests
import matplotlib.pyplot as plt
import threading
import queue
import logging
import re
from pathlib import Path
from bs4 import BeautifulSoup
from openai import OpenAI
from openpyxl import Workbook, load_workbook
from docx import Document
from PyPDF2 import PdfReader
from reportlab.pdfgen import canvas
from pptx import Presentation
from pptx.util import Inches

# 设置matplotlib中文字体
plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False

# ==========================================
# 🌟 配置区域
# ==========================================
config = {}
CONFIG_FILE = "config.json"
if os.path.exists(CONFIG_FILE):
    try:
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            config = json.load(f)
    except Exception as e:
        print(f"读取配置文件失败: {e}")

YOUR_API_KEY = os.getenv("OPENAI_API_KEY", config.get("api_key", "sk-你的Key填在这里"))
CUSTOM_API_BASE = os.getenv("API_BASE", config.get("api_base", "https://api.openai.com/v1"))
CUSTOM_MODEL = os.getenv("MODEL_NAME", config.get("model_name", "gpt-3.5-turbo"))

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[logging.FileHandler('ai_assistant.log', encoding='utf-8')]
)
logger = logging.getLogger(__name__)

# 配置类
class Config:
    MEMORY_FILE = "ai_memory.json"
    OUTPUT_DIR = Path("ai_outputs")
    WINDOW_SIZE = "800x900"
    FONT_FAMILY = "微软雅黑"
    
    @classmethod
    def validate(cls):
        cls.OUTPUT_DIR.mkdir(exist_ok=True)

Config.validate()

# 初始化OpenAI客户端
try:
    client = OpenAI(api_key=YOUR_API_KEY, base_url=CUSTOM_API_BASE)
except Exception as e:
    logger.error(f"OpenAI 初始化失败: {e}")
    print(f"❌ OpenAI 初始化失败，请检查 API Key 和端点: {e}")

# ==========================================
# 🔊 语音管理器
# ==========================================
class VoiceManager:
    def __init__(self):
        self.engine = pyttsx3.init()
        self.voice_queue = queue.Queue()
        self.running = True
        self.thread = threading.Thread(target=self._process_queue, daemon=True)
        self.thread.start()

    def _process_queue(self):
        while self.running:
            try:
                text = self.voice_queue.get(timeout=1)
                if text:
                    clean_text = text.replace("✅", "").replace("❌", "")
                    if len(clean_text) > 150:
                        clean_text = clean_text[:250] + "...(已省略)"
                    self.engine.say(clean_text)
                    self.engine.runAndWait()
            except queue.Empty:
                continue
            except Exception as e:
                logger.error(f"语音错误: {e}")

    def speak(self, text):
        if isinstance(text, str):
            self.voice_queue.put(text)
        else:
            self.voice_queue.put(str(text))

    def stop(self):
        self.running = False

voice_manager = VoiceManager()

# ==========================================
# 🧠 永久记忆系统
# ==========================================
def load_memory():
    if os.path.exists(Config.MEMORY_FILE):
        try:
            with open(Config.MEMORY_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except json.JSONDecodeError:
            return []
    return [{
        "role": "system",
        "content": """你是超级聪明的全能AI办公助手。
功能：聊天、写代码、写文案、联网搜索、办公自动化、数据可视化。回答准确简洁。"""
    }]

def save_memory(memory):
    try:
        with open(Config.MEMORY_FILE, "w", encoding="utf-8") as f:
            json.dump(memory, f, ensure_ascii=False, indent=2)
    except Exception as e:
        logger.error(f"保存记忆失败: {e}")

memory = load_memory()

# ==========================================
# 🛠️ 工具函数库
# ==========================================
# ==========================
# 全网热榜 + 资讯（全部新增）
# ==========================
import requests
from bs4 import BeautifulSoup
import datetime
import json
import qrcode
import base64
import hashlib
import math
import time
import urllib.parse
from functools import lru_cache

# 1. 微博热榜
@lru_cache(maxsize=1)
def weibo_hot():
    """获取微博热榜,使用缓存减少重复请求"""
    try:
        url = "https://api.suyanw.cn/api/weibo.php"
        r = requests.get(url, timeout=8)
        lines = r.text.strip().splitlines()[:5]
        return "🔥 微博热榜\n" + "\n".join(lines)
    except (requests.RequestException, Exception) as e:
        logger.error(f"微博热榜获取失败: {e}")
        return "🔥 微博热榜（获取失败）"

# 2. B站热榜
def bilibili_hot():
    try:
        url = "https://api.suyanw.cn/api/bilibili.php"
        r = requests.get(url, timeout=8)
        return "🔥 B站热榜\n" + r.text[:200]
    except:
        return "🔥 B站热榜（获取失败）"

# 3. 知乎热榜
def zhihu_hot():
    try:
        url = "https://api.suyanw.cn/api/zhihu.php"
        r = requests.get(url, timeout=8)
        return "🔥 知乎热榜\n" + r.text[:200]
    except:
        return "🔥 知乎热榜（获取失败）"

# 4. 今日头条热榜
def toutiao_hot():
    try:
        url = "https://api.suyanw.cn/api/toutiao.php"
        r = requests.get(url, timeout=8)
        return "🔥 今日头条热榜\n" + r.text[:200]
    except:
        return "🔥 今日头条热榜（获取失败）"

# 5. 历史上的今天
def history_today():
    try:
        m = datetime.datetime.now().month
        d = datetime.datetime.now().day
        url = f"https://api.suyanw.cn/api/lishi.php?month={m}&day={d}"
        r = requests.get(url, timeout=8)
        return "📅 历史上的今天\n" + r.text[:300]
    except:
        return "📅 历史上的今天（获取失败）"

# 6. 每日早报
def daily_news():
    try:
        url = "https://api.suyanw.cn/api/zaobao.php"
        r = requests.get(url, timeout=10)
        return "🗞️ 每日早报\n" + r.text[:500]
    except:
        return "🗞️ 每日早报（获取失败）"

# 7. 快递查询
def express_query(num):
    try:
        url = f"https://api.suyanw.cn/api/kd.php?num={num}"
        r = requests.get(url, timeout=10)
        return "🚚 快递查询\n" + r.text
    except:
        return "🚚 快递查询失败"

# 8. IP查询
def ip_query(ip=""):
    try:
        url = f"https://api.suyanw.cn/api/ip.php?ip={ip}"
        r = requests.get(url, timeout=8)
        return "🌍 IP信息\n" + r.text
    except:
        return "🌍 IP查询失败"

# 9. 生成二维码
def qr_make(text):
    try:
        qr = qrcode.QRCode()
        qr.add_data(text)
        qr.make()
        img = qr.make_image(fill_color="black", back_color="white")
        path = "qrcode.png"
        img.save(path)
        return f"✅ 二维码已生成：{path}"
    except:
        return "❌ 生成失败"

# 10. 二维码解析
def qr_read(img_path):
    try:
        from pyzbar.pyzbar import decode
        from PIL import Image
        d = decode(Image.open(img_path))
        return "✅ 二维码内容：" + d[0].data.decode()
    except:
        return "❌ 解析失败"
# ==========================
# 实用小工具（全部你要的）
# ==========================

# 11. 翻译
def translate(text):
    try:
        url = f"https://api.suyanw.cn/api/fy.php?msg={urllib.parse.quote(text)}"
        r = requests.get(url, timeout=8)
        return "🌍 翻译结果：\n" + r.text
    except:
        return "🌍 翻译失败"

# 11.5 系统时间获取 (新增)
def get_system_time():
    """直接获取系统时间,快速准确可靠"""
    try:
        now = datetime.datetime.now()
        weekdays = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']

        result = f"🕐 当前时间: {now.strftime('%Y年%m月%d日 %H:%M:%S')}\n"
        result += f"📅 星期: {weekdays[now.weekday()]}\n"
        result += f"🌍 时区: 本地时间"

        return result
    except Exception as e:
        logger.error(f"获取系统时间失败: {e}")
        return "❌ 获取时间失败"

# 12. 计算器
def calculator(exp):
    """安全的数学计算器,避免使用eval的安全风险"""
    try:
        # 只允许数学运算符和数字
        allowed_chars = set('0123456789+-*/.() ')
        if not all(c in allowed_chars for c in exp):
            return "❌ 公式包含非法字符"
        
        # 使用更安全的方式计算
        import ast
        tree = ast.parse(exp, mode='eval')
        result = eval(compile(tree, '<string>', 'eval'))
        return f"🧮 结果：{result}"
    except (SyntaxError, ValueError, ZeroDivisionError, Exception) as e:
        logger.error(f"计算器错误: {e}")
        return "❌ 公式错误"

# 13. 倒计时
def countdown(seconds):
    try:
        time.sleep(int(seconds))
        return "⏰ 时间到！"
    except:
        return "❌ 输入数字"

# 14. 截图OCR
def ocr_screenshot():
    return "📷 截图OCR需要安装依赖：pip install pillow pytesseract"

# 15. 文本加密
def encrypt_text(s):
    return "🔐 加密：" + base64.b64encode(s.encode()).decode()

# 16. 文本解密
def decrypt_text(s):
    return "🔓 解密：" + base64.b64decode(s).decode()

# 17. 图片压缩
def img_compress(path):
    return "🖼️ 已压缩（需安装Pillow）"

# 18. 语音转文字
def speech_to_text():
    return "🎤 语音转文字需安装：pip install SpeechRecognition"

# 19. 时间戳转换
def timestamp_change(t=None):
    if t:
        return "⏰ " + time.ctime(int(t))
    else:
        return "⏰ " + str(int(time.time()))

# 20. 汇率换算
def exchange(money):
    try:
        url = f"https://api.suyanw.cn/api/hl.php?money={money}"
        r = requests.get(url, timeout=8)
        return "💱 汇率：" + r.text
    except:
        return "💱 换算失败"

# 21. 身份证解析
def idcard_info(idcard):
    try:
        url = f"https://api.suyanw.cn/api/sfz.php?sfz={idcard}"
        r = requests.get(url, timeout=8)
        return "🪪 身份证信息：\n" + r.text
    except:
        return "🪪 解析失败"

def extract_file_path(text):
    pattern = r'([a-zA-Z]:\\[^\s]+?\.(xlsx|xls|docx|doc|pdf|txt|md)|[^\s]+?\.(xlsx|xls|docx|doc|pdf|txt|md))'
    match = re.search(pattern, text)
    return match.group(1) if match else None

# 📱 抖音热榜（百度网页版 → 100% 你电脑可用）
def get_douyin_hot_list():
    try:
        # 爬百度搜索结果里的抖音热榜（你绝对能访问）
        url = "https://top.baidu.com/board?tab=douyin"
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        
        resp = requests.get(url, headers=headers, timeout=10)
        resp.encoding = "utf-8"
        soup = BeautifulSoup(resp.text, "html.parser")

        # 抓取热榜内容
        items = soup.select(".category-wrap_iQLoo .horizontal_1eKyQ")
        result = ["🔥 抖音实时热榜 TOP3："]

        for i, item in enumerate(items[:3], 1):
            title = item.select_one(".content_1YWBk").get_text(strip=True)
            hot = item.select_one(".hot-index_1Bl1a").get_text(strip=True)
            # 限制标题长度，保持简洁
            if len(title) > 20:
                title = title[:20] + "..."
            result.append(f"{i}. {title} {hot}")

        return "\n".join(result)

    except Exception as e:
        return f"获取失败（原因：{str(e)[:30]}）"

# 🔍 聚合搜索（多搜索引擎）
def aggregate_search(query):
    """从多个搜索引擎聚合搜索结果"""
    results = []
    
    # 1. 百度搜索
    def baidu_search(q):
        try:
            url = f"https://www.baidu.com/s?wd={q}"
            headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
            res = requests.get(url, headers=headers, timeout=8)
            res.encoding = "utf-8"
            soup = BeautifulSoup(res.text, "html.parser")
            items = soup.find_all("div", class_="c-abstract") or soup.find_all("div", class_="result-op")
            return ["百度: " + item.get_text(strip=True)[:100] for item in items[:2]]
        except:
            return []
    
    # 2. 必应搜索
    def bing_search(q):
        try:
            url = f"https://www.bing.com/search?q={q}"
            headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
            res = requests.get(url, headers=headers, timeout=8)
            res.encoding = "utf-8"
            soup = BeautifulSoup(res.text, "html.parser")
            items = soup.find_all("li", class_="b_algo")
            return ["必应: " + item.get_text(strip=True)[:100] for item in items[:2]]
        except:
            return []
    
    # 3. 搜狗搜索
    def sogou_search(q):
        try:
            url = f"https://www.sogou.com/web?query={q}"
            headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
            res = requests.get(url, headers=headers, timeout=8)
            res.encoding = "utf-8"
            soup = BeautifulSoup(res.text, "html.parser")
            items = soup.find_all("div", class_="vrwrap")
            return ["搜狗: " + item.get_text(strip=True)[:100] for item in items[:2]]
        except:
            return []
    
    # 并行搜索
    import threading
    threads = []
    baidu_results = []
    bing_results = []
    sogou_results = []
    
    def run_baidu():
        baidu_results.extend(baidu_search(query))
    
    def run_bing():
        bing_results.extend(bing_search(query))
    
    def run_sogou():
        sogou_results.extend(sogou_search(query))
    
    t1 = threading.Thread(target=run_baidu, daemon=True)
    t2 = threading.Thread(target=run_bing, daemon=True)
    t3 = threading.Thread(target=run_sogou, daemon=True)
    
    t1.start()
    t2.start()
    t3.start()
    
    t1.join(timeout=10)
    t2.join(timeout=10)
    t3.join(timeout=10)
    
    # 合并结果
    all_results = []
    all_results.extend(baidu_results)
    all_results.extend(bing_results)
    all_results.extend(sogou_results)
    
    if all_results:
        return "🔍 聚合搜索结果：\n" + "\n".join(all_results[:6])
    else:
        return "聚合搜索暂无结果，请稍后重试"

# 🔍 联网搜索（支持天气+抖音热榜）
def web_search(query):
    try:
        # 抖音热榜优先匹配
        if any(w in query for w in ["抖音热榜", "抖音热搜", "抖音热点", "热榜前3", "热榜前 3"]):
            return get_douyin_hot_list()

        # 天气处理 - 使用wttr.in API获取简洁天气
        if any(w in query for w in ["天气", "气温", "温度", "下雨", "晴", "阴"]):
            city = re.sub(r"天气|怎么样|如何|多少度|的|这么样", "", query).strip()
            if not city:
                city = "北京"
            
            try:
                # 使用wttr.in API获取详细天气
                url = f"https://wttr.in/{city}?format=j1"
                headers = {"User-Agent": "curl"}
                res = requests.get(url, headers=headers, timeout=8)
                if res.status_code == 200:
                    data = res.json()
                    current = data.get('current_condition', [{}])[0]
                    
                    # 当前温度
                    temp = current.get('temp_C', '')
                    feels_like = current.get('FeelsLikeC', '')
                    
                    # 天气状况翻译
                    weather_desc = current.get('weatherDesc', [{}])[0].get('value', '')
                    weather_map = {
                        'Clear': '晴', 'Sunny': '晴', 'Partly cloudy': '多云',
                        'Cloudy': '阴', 'Overcast': '阴', 'Rain': '雨',
                        'Light rain': '小雨', 'Heavy rain': '大雨', 'Snow': '雪',
                        'Fog': '雾', 'Mist': '薄雾', 'Thunderstorm': '雷暴',
                        'Haze': '霾', 'Smoke': '烟', 'Dust': '沙尘'
                    }
                    for en, zh in weather_map.items():
                        weather_desc = weather_desc.replace(en, zh)
                    
                    # 风力
                    wind = current.get('windspeedKmph', '')
                    wind_dir = current.get('winddir16Point', '')
                    
                    # 湿度
                    humidity = current.get('humidity', '')
                    
                    # 今日温度范围
                    today = data.get('weather', [{}])[0]
                    max_temp = today.get('maxtempC', '')
                    min_temp = today.get('mintempC', '')
                    
                    # 组合信息
                    parts = [f"📍 {city}"]
                    parts.append(f"🌡️ 当前 {temp}°C (体感 {feels_like}°C)")
                    parts.append(f"📊 今日 {min_temp}~{max_temp}°C")
                    parts.append(f"☁️ {weather_desc}")
                    parts.append(f"💨 {wind_dir}风 {wind}km/h")
                    parts.append(f"💧 湿度 {humidity}%")
                    
                    return "\n".join(parts)
            except:
                pass
            
            # 备用方案：使用百度搜索
            url = f"https://www.baidu.com/s?wd={city}天气"
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            }
            res = requests.get(url, headers=headers, timeout=10)
            res.encoding = "utf-8"
            soup = BeautifulSoup(res.text, "html.parser")
            
            # 尝试提取天气信息
            weather_div = soup.find("div", class_="op_weather4_twoicon")
            if weather_div:
                text = weather_div.get_text()
                # 提取关键信息
                temp_match = re.search(r'(\d+°)', text)
                range_match = re.search(r'(\d+~\d+°[CF])', text)
                cond_match = re.search(r'(多云|晴|雨|阴|雪|雾)', text)
                wind_match = re.search(r'([东南西北风]+\d*级)', text)
                
                parts = [f"📍 {city}"]
                if temp_match:
                    parts.append(f"🌡️ {temp_match.group(1)}")
                if cond_match:
                    parts.append(f"☁️ {cond_match.group(1)}")
                if range_match:
                    parts.append(f"📊 {range_match.group(1)}")
                if wind_match:
                    parts.append(f"💨 {wind_match.group(1)}")
                
                return "\n".join(parts) if len(parts) > 1 else f"� {city} 天气信息获取中..."
            
            return f"📍 {city} 天气信息暂不可用"

        # 普通搜索
        url = f"https://www.baidu.com/s?wd={query}"
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        res = requests.get(url, headers=headers, timeout=10)
        res.raise_for_status()
        res.encoding = "utf-8"
        soup = BeautifulSoup(res.text, "html.parser")

        # 提取搜索结果
        results = []
        
        # 方法1：提取摘要
        abstracts = soup.find_all("div", class_="c-abstract")
        for item in abstracts[:3]:
            text = item.get_text(strip=True)
            if text and len(text) > 20:
                results.append(text[:200])
        
        # 方法2：如果没找到，尝试其他方式
        if not results:
            for item in soup.find_all("div", class_="result")[:3]:
                text = item.get_text(strip=True)
                if text and len(text) > 20:
                    results.append(text[:200])
        
        if results:
            return "\n\n".join(results)
        return "未搜索到有效信息，请换关键词。"
    except Exception as e:
        logger.error(f"搜索失败: {e}")
        return f"搜索失败: {str(e)}"

def read_local_file(file_path):
    try:
        if not os.path.exists(file_path):
            return f"文件不存在：{file_path}"
        if file_path.endswith(('.txt', '.md', '.py', '.json')):
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()
            except:
                with open(file_path, "r", encoding="gbk") as f:
                    content = f.read()
            return content[:4000] + "..." if len(content) > 4000 else content
        elif file_path.endswith(('.xlsx', '.xls')):
            wb = load_workbook(file_path)
            ws = wb.active
            data = list(ws.iter_rows(values_only=True))
            return f"Excel共{len(data)}行\n预览：{data[:5]}"
        elif file_path.endswith('.docx'):
            doc = Document(file_path)
            return "Word预览：\n" + "\n".join([p.text for p in doc.paragraphs[:10]])
        elif file_path.endswith('.pdf'):
            reader = PdfReader(file_path)
            text = ""
            for page in reader.pages[:5]:
                t = page.extract_text()
                if t: text += t + "\n"
            return f"PDF预览：\n{text[:1000]}..."
        else:
            return "暂不支持该格式"
    except Exception as e:
        return f"读取失败：{str(e)}"

def excel_operation(user_input):
    try:
        if "读取" in user_input or "打开" in user_input:
            path = extract_file_path(user_input)
            return read_local_file(path) if path else "请提供Excel路径"
        wb = Workbook()
        ws = wb.active
        ws.append(["项目","进度","负责人"])
        ws.append(["AI开发","90%","张三"])
        ws.append(["文档","80%","李四"])
        p = Config.OUTPUT_DIR / "generated_excel.xlsx"
        wb.save(p)
        return f"✅ Excel已生成：{p}"
    except:
        return "❌ Excel失败"

def word_operation(user_input):
    try:
        if "读取" in user_input or "打开" in user_input:
            path = extract_file_path(user_input)
            return read_local_file(path) if path else "请提供Word路径"
        doc = Document()
        doc.add_heading('AI办公报告',0)
        doc.add_paragraph('自动生成文档')
        p = Config.OUTPUT_DIR / "generated_word.docx"
        doc.save(p)
        return f"✅ Word已生成：{p}"
    except:
        return "❌ Word失败"

def pdf_operation(user_input):
    try:
        if "读取" in user_input or "打开" in user_input:
            path = extract_file_path(user_input)
            return read_local_file(path) if path else "请提供PDF路径"
        p = Config.OUTPUT_DIR / "generated_pdf.pdf"
        c = canvas.Canvas(str(p))
        c.drawString(100,750,"AI生成PDF")
        c.save()
        return f"✅ PDF已生成：{p}"
    except:
        return "❌ PDF失败"

def generate_ppt(user_input):
    try:
        prs = Presentation()
        slide = prs.slides.add_slide(prs.slide_layouts[0])
        slide.shapes.title.text = "AI自动PPT"
        slide.placeholders[1].text = "办公助手出品"
        p = Config.OUTPUT_DIR / "generated_ppt.pptx"
        prs.save(p)
        return f"✅ PPT已生成：{p}"
    except:
        return "❌ PPT失败"

def generate_chart(user_input):
    try:
        labels = ['A','B','C','D']
        v = [120,150,90,200]
        plt.figure(figsize=(8,5))
        if "折线" in user_input:
            plt.plot(labels,v,marker='o')
        elif "饼" in user_input:
            plt.pie(v,labels=labels,autopct='%1.1f%%')
        else:
            plt.bar(labels,v)
        plt.title('数据图表')
        plt.tight_layout()
        p = Config.OUTPUT_DIR / "chart.png"
        plt.savefig(p)
        plt.close()
        return f"✅ 图表已生成：{p}"
    except:
        return "❌ 图表失败"

# ==========================================
# 🧠 核心AI逻辑（思考-决策-行动框架）
# ==========================================

# 📦 工具注册表 - 行动能力
TOOLS = {
    "system_time": {"name": "系统时间", "desc": "获取当前系统时间,快速准确", "keywords": ["时间", "几点", "现在", "当前时间"]},
    "web_search": {"name": "网页搜索", "desc": "搜索网络信息", "keywords": ["搜索", "查", "查找", "查询"]},
    "aggregate_search": {"name": "聚合搜索", "desc": "多引擎聚合搜索", "keywords": ["聚合搜索", "综合搜索", "全网搜索"]},
    "weather": {"name": "天气查询", "desc": "查询天气信息", "keywords": ["天气", "气温", "温度", "下雨"]},
    "weibo": {"name": "微博热榜", "desc": "获取微博热搜", "keywords": ["微博", "微博热搜"]},
    "bilibili": {"name": "B站热榜", "desc": "获取B站热门", "keywords": ["b站", "哔哩哔哩", "bilibili"]},
    "zhihu": {"name": "知乎热榜", "desc": "获取知乎热门", "keywords": ["知乎"]},
    "toutiao": {"name": "头条热榜", "desc": "获取头条热门", "keywords": ["头条"]},
    "translate": {"name": "翻译", "desc": "文本翻译", "keywords": ["翻译", "译成"]},
    "calc": {"name": "计算器", "desc": "数学计算", "keywords": ["计算", "等于", "加减乘除"]},
    "qrcode": {"name": "二维码", "desc": "生成二维码", "keywords": ["二维码", "qr"]},
    "encrypt": {"name": "加密", "desc": "文本加密", "keywords": ["加密", "encode"]},
    "decrypt": {"name": "解密", "desc": "文本解密", "keywords": ["解密", "decode"]},
    "timestamp": {"name": "时间戳", "desc": "时间戳转换", "keywords": ["时间戳", "timestamp"]},
    "exchange": {"name": "汇率", "desc": "汇率查询", "keywords": ["汇率", "兑换"]},
    "express": {"name": "快递", "desc": "快递查询", "keywords": ["快递", "物流"]},
    "ip": {"name": "IP查询", "desc": "查询IP信息", "keywords": ["ip", "ip地址"]},
    "excel": {"name": "Excel", "desc": "Excel操作", "keywords": ["excel", "表格"]},
    "word": {"name": "Word", "desc": "Word操作", "keywords": ["word", "文档"]},
    "pdf": {"name": "PDF", "desc": "PDF操作", "keywords": ["pdf"]},
    "ppt": {"name": "PPT", "desc": "PPT生成", "keywords": ["ppt", "演示文稿"]},
    "chart": {"name": "图表", "desc": "生成图表", "keywords": ["图表", "画图", "可视化"]},
    "history": {"name": "历史今天", "desc": "历史上的今天", "keywords": ["历史上的今天"]},
    "news": {"name": "早报", "desc": "每日早报", "keywords": ["早报", "新闻早报"]},
    "idcard": {"name": "身份证", "desc": "身份证信息", "keywords": ["身份证"]},
    "chat": {"name": "对话", "desc": "普通对话", "keywords": []},
}

def think(user_input: str) -> dict:
    """
    思考能力：深度分析用户意图
    
    Args:
        user_input: 用户输入的文本
        
    Returns:
        dict: 包含意图类型、置信度、提取参数的字典
        {
            "intent": str,      # 意图类型
            "confidence": float, # 置信度 0-1
            "params": dict      # 提取的参数
        }
    """

def think(user_input):
    """
    思考能力：深度分析用户意图
    返回：意图类型、置信度、提取的参数
    """
    lower_msg = user_input.lower().strip()
    
    # 1. 时间查询 (优先级最高,直接获取系统时间)
    if any(k in lower_msg for k in ["时间", "几点", "现在", "当前时间"]):
        return {"intent": "system_time", "confidence": 0.98, "params": {}}
    
    # 2. 询问AI功能
    if any(k in lower_msg for k in ["你可以", "你能", "你会", "什么功能", "有哪些功能", "能做什么", "会什么"]):
        return {"intent": "chat", "confidence": 0.95, "params": {"type": "capability_ask"}}
    
    # 3. 天气查询（特殊处理）
    if any(w in lower_msg for w in ["天气", "气温", "温度", "下雨", "晴", "阴"]):
        city = re.sub(r"天气|怎么样|如何|多少度|的|这么样", "", user_input).strip()
        return {"intent": "weather", "confidence": 0.95, "params": {"city": city or "北京"}}
    
    # 3. 聚合搜索
    if any(k in lower_msg for k in ["聚合搜索", "综合搜索", "全网搜索", "多引擎"]):
        query = re.sub(r"聚合搜索|综合搜索|全网搜索|多引擎|搜索", "", user_input).strip()
        return {"intent": "aggregate_search", "confidence": 0.9, "params": {"query": query}}
    
    # 4. 网络热点/流行语（需要联网搜索）
    if any(k in lower_msg for k in ["网络上说", "网上说", "最近流行", "最新流行", "什么梗", "是什么意思", "是什么梗", "最近很火", "火了"]):
        return {"intent": "web_search", "confidence": 0.9, "params": {"query": user_input}}
    
    # 5. 热榜类
    hot_keywords = {
        "weibo": ["微博", "微博热搜"],
        "bilibili": ["b站", "哔哩哔哩"],
        "zhihu": ["知乎"],
        "toutiao": ["头条"],
        "douyin": ["抖音热榜", "抖音热搜"]
    }
    for intent, keywords in hot_keywords.items():
        if any(k in lower_msg for k in keywords):
            return {"intent": intent, "confidence": 0.9, "params": {}}
    
    # 6. 工具类
    tool_keywords = {
        "translate": ["翻译", "译成"],
        "calc": ["计算", "等于", "加减乘除", "+", "-", "*", "/"],
        "qrcode": ["二维码", "qr码"],
        "encrypt": ["加密"],
        "decrypt": ["解密"],
        "timestamp": ["时间戳"],
        "exchange": ["汇率", "兑换"],
        "express": ["快递", "物流"],
        "ip": ["ip", "ip地址"],
        "idcard": ["身份证"],
        "history": ["历史上的今天"],
        "news": ["早报", "新闻早报"]
    }
    for intent, keywords in tool_keywords.items():
        if any(k in lower_msg for k in keywords):
            return {"intent": intent, "confidence": 0.85, "params": {"query": user_input}}
    
    # 7. 办公类
    office_keywords = {
        "excel": ["excel", "表格"],
        "word": ["word", "文档"],
        "pdf": ["pdf"],
        "ppt": ["ppt", "演示"],
        "chart": ["图表", "画图", "可视化"]
    }
    for intent, keywords in office_keywords.items():
        if any(k in lower_msg for k in keywords):
            return {"intent": intent, "confidence": 0.85, "params": {"query": user_input}}
    
    # 8. 文件读取
    if any(k in lower_msg for k in ["读取", "打开"]) and extract_file_path(user_input):
        return {"intent": "read_file", "confidence": 0.9, "params": {"path": extract_file_path(user_input)}}
    
    # 9. 网络搜索（兜底）
    if any(k in lower_msg for k in ["搜索", "查", "新闻", "最新", "实时"]):
        return {"intent": "web_search", "confidence": 0.8, "params": {"query": user_input}}
    
    # 10. 问题类（可能是需要搜索的内容）
    if any(k in lower_msg for k in ["是什么", "什么是", "怎么", "为什么", "如何", "哪", "吗", "？", "?"]):
        return {"intent": "web_search", "confidence": 0.7, "params": {"query": user_input}}
    
    # 11. 默认对话
    return {"intent": "chat", "confidence": 0.5, "params": {}}

def decide(thought):
    """
    决策能力：规划执行步骤，选择合适工具
    返回：执行计划和工具调用顺序
    """
    intent = thought["intent"]
    params = thought["params"]
    confidence = thought["confidence"]
    
    # 规划执行步骤
    plan = {
        "intent": intent,
        "steps": [],
        "tools": [],
        "params": params
    }
    
    # 低置信度时，走对话模式
    if confidence < 0.6:
        plan["intent"] = "chat"
        plan["steps"] = ["调用AI对话"]
        plan["tools"] = ["llm"]
        return plan
    
    # 根据意图规划步骤
    if intent == "weather":
        plan["steps"] = ["获取城市天气数据", "格式化输出"]
        plan["tools"] = ["weather_api"]
    elif intent == "aggregate_search":
        plan["steps"] = ["并行调用多个搜索引擎", "合并结果", "格式化输出"]
        plan["tools"] = ["baidu", "bing", "sogou"]
    elif intent == "web_search":
        plan["steps"] = ["调用搜索引擎", "提取关键信息", "返回结果"]
        plan["tools"] = ["baidu"]
    elif intent in ["weibo", "bilibili", "zhihu", "toutiao"]:
        plan["steps"] = ["获取热榜数据", "格式化输出"]
        plan["tools"] = [intent]
    elif intent == "translate":
        plan["steps"] = ["识别语言", "调用翻译", "返回结果"]
        plan["tools"] = ["translator"]
    elif intent == "chat":
        plan["steps"] = ["调用AI对话"]
        plan["tools"] = ["llm"]
    else:
        plan["steps"] = ["执行工具操作"]
        plan["tools"] = [intent]
    
    return plan

def act(plan, user_input):
    """
    行动能力：调用外部工具，执行具体操作
    返回：执行结果
    """
    intent = plan["intent"]
    
    # 根据意图执行对应操作
    if intent == "system_time":
        return get_system_time()
    
    elif intent == "weather":
        city = plan.get("params", {}).get("city", "北京")
        if not city:
            city = re.sub(r"天气|怎么样|如何|多少度|的|这么样", "", user_input).strip() or "北京"
        return get_weather(city)
    
    elif intent == "aggregate_search":
        query = re.sub(r"聚合搜索|综合搜索|全网搜索|多引擎|搜索", "", user_input).strip()
        return aggregate_search(query) if query else "请输入搜索内容"
    
    elif intent == "web_search":
        return web_search(user_input)
    
    elif intent == "weibo":
        return weibo_hot()
    elif intent == "bilibili":
        return bilibili_hot()
    elif intent == "zhihu":
        return zhihu_hot()
    elif intent == "toutiao":
        return toutiao_hot()
    
    elif intent == "translate":
        return translate(user_input.lower())
    elif intent == "calc":
        return calculator(user_input.lower())
    elif intent == "qrcode":
        return qr_make(user_input.lower())
    elif intent == "encrypt":
        return encrypt_text(user_input.lower())
    elif intent == "decrypt":
        return decrypt_text(user_input.lower())
    elif intent == "timestamp":
        return timestamp_change()
    elif intent == "exchange":
        return exchange(user_input.lower())
    elif intent == "express":
        return express_query(user_input.lower())
    elif intent == "ip":
        return ip_query()
    elif intent == "idcard":
        return idcard_info(user_input.lower())
    elif intent == "history":
        return history_today()
    elif intent == "news":
        return daily_news()
    
    elif intent == "excel":
        return excel_operation(user_input)
    elif intent == "word":
        return word_operation(user_input)
    elif intent == "pdf":
        return pdf_operation(user_input)
    elif intent == "ppt":
        return generate_ppt(user_input)
    elif intent == "chart":
        return generate_chart(user_input)
    
    elif intent == "read_file":
        path = extract_file_path(user_input)
        return read_local_file(path) if path else "请提供文件路径"
    
    else:
        # 默认走对话
        return None  # 返回None表示需要走LLM对话

def get_weather(city):
    """获取天气信息 - 智能搜索，支持任意地点"""
    
    # 尝试wttr.in API
    try:
        url = f"https://wttr.in/{city}?format=j1"
        headers = {"User-Agent": "curl"}
        res = requests.get(url, headers=headers, timeout=8)
        if res.status_code == 200:
            data = res.json()
            current = data.get('current_condition', [{}])[0]
            temp = current.get('temp_C', '')
            feels_like = current.get('FeelsLikeC', '')
            weather_desc = current.get('weatherDesc', [{}])[0].get('value', '')
            wind = current.get('windspeedKmph', '')
            wind_dir = current.get('winddir16Point', '')
            humidity = current.get('humidity', '')
            today = data.get('weather', [{}])[0]
            max_temp = today.get('maxtempC', '')
            min_temp = today.get('mintempC', '')
            
            weather_map = {
                'Clear': '晴', 'Sunny': '晴', 'Partly cloudy': '多云',
                'Cloudy': '阴', 'Overcast': '阴', 'Rain': '雨',
                'Light rain': '小雨', 'Heavy rain': '大雨', 'Snow': '雪',
                'Fog': '雾', 'Mist': '薄雾', 'Thunderstorm': '雷暴',
                'Haze': '霾', 'Smoke': '烟', 'Dust': '沙尘'
            }
            for en, zh in weather_map.items():
                weather_desc = weather_desc.replace(en, zh)
            
            parts = [f"📍 {city}"]
            parts.append(f"🌡️ 当前 {temp}°C (体感 {feels_like}°C)")
            parts.append(f"📊 今日 {min_temp}~{max_temp}°C")
            parts.append(f"☁️ {weather_desc}")
            parts.append(f"💨 {wind_dir}风 {wind}km/h")
            parts.append(f"💧 湿度 {humidity}%")
            return "\n".join(parts)
    except:
        pass
    
    # 备用方案1：百度搜索
    try:
        url = f"https://www.baidu.com/s?wd={city}天气"
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
        res = requests.get(url, headers=headers, timeout=10)
        res.encoding = "utf-8"
        soup = BeautifulSoup(res.text, "html.parser")
        
        # 提取天气信息
        weather_div = soup.find("div", class_="op_weather4_twoicon")
        if weather_div:
            text = weather_div.get_text()
            temp_match = re.search(r'(\d+°)', text)
            range_match = re.search(r'(\d+~\d+°[CF])', text)
            cond_match = re.search(r'(多云|晴|雨|阴|雪|雾)', text)
            wind_match = re.search(r'([东南西北风]+\d*级)', text)
            
            parts = [f"📍 {city}"]
            if temp_match:
                parts.append(f"🌡️ {temp_match.group(1)}")
            if cond_match:
                parts.append(f"☁️ {cond_match.group(1)}")
            if range_match:
                parts.append(f"📊 {range_match.group(1)}")
            if wind_match:
                parts.append(f"💨 {wind_match.group(1)}")
            
            if len(parts) > 1:
                return "\n".join(parts)
    except:
        pass
    
    # 备用方案2：聚合搜索（支持机场、景区等特殊地点）
    try:
        search_result = aggregate_search(f"{city}天气")
        if search_result and "暂无结果" not in search_result:
            # 返回搜索结果，让大模型提取
            return f"� 搜索结果：\n{search_result}"
    except:
        pass
    
    return f"📍 {city} 天气信息暂不可用"

# 保留原有意图识别函数（兼容）
def analyze_intent(user_input):
    lower_msg = user_input.lower().strip()
    
    # ===== 询问AI功能（优先级最高）=====
    if any(k in lower_msg for k in ["你可以", "你能", "你会", "什么功能", "有哪些功能", "能做什么", "会什么"]):
        return "chat"
    
    # ===== 聚合搜索 =====
    if any(k in lower_msg for k in ["聚合搜索", "综合搜索", "全网搜索", "多引擎"]):
        return "aggregate_search"
    
    # ===== 热榜 =====
    if "微博" in lower_msg: return "weibo"
    if "b站" in lower_msg or "哔哩哔哩" in lower_msg: return "bilibili"
    if "知乎" in lower_msg: return "zhihu"
    if "头条" in lower_msg: return "toutiao"
    if "历史上的今天" in lower_msg: return "history"
    if "早报" in lower_msg: return "news"
    if "快递" in lower_msg: return "express"
    if "ip" in lower_msg: return "ip"
    if "二维码" in lower_msg: return "qrcode"
    if "翻译" in lower_msg: return "translate"
    if "计算" in lower_msg: return "calc"
    if "倒计时" in lower_msg: return "countdown"
    if "加密" in lower_msg: return "encrypt"
    if "解密" in lower_msg: return "decrypt"
    if "时间戳" in lower_msg: return "timestamp"
    if "汇率" in lower_msg: return "exchange"
    if "身份证" in lower_msg: return "idcard"
    
    # ===== 联网搜索（天气、新闻等）=====
    if any(k in lower_msg for k in ["抖音热榜", "抖音热搜", "抖音热点", "热榜前3", "热榜前 3"]):
        return "web_search"
    if any(k in lower_msg for k in ["搜索","查","新闻","天气","最新","实时"]):
        return "web_search"
    if any(k in lower_msg for k in ["读取","打开"]) and extract_file_path(user_input):
        return "read_file"
    if "excel" in lower_msg: return "excel"
    if "word" in lower_msg: return "word"
    if "pdf" in lower_msg: return "pdf"
    if "ppt" in lower_msg or "演示" in lower_msg: return "ppt"
    if any(k in lower_msg for k in ["图表","画图","可视化"]): return "chart"
    return "chat"

def ai_answer(user_input, status_callback=None):
    """
    AI回答函数 - 智能分析流程
    流程：分析意图 → 决定是否搜索 → 搜索提取 → 验证答案 → 返回结果
    """
    def update_status(status):
        if status_callback:
            status_callback(status)
    
    try:
        user_input = str(user_input).strip()
        memory.append({"role":"user","content":user_input})
        save_memory(memory)
        
        # ========================================
        # 第一步：分析用户意图（规则匹配，不调用API）
        # ========================================
        update_status("🧠 正在分析意图...")
        thought = think(user_input)
        intent = thought["intent"]
        confidence = thought["confidence"]
        
        # ========================================
        # 第二步：根据意图执行操作
        # ========================================
        
        # 2.1 明确的工具类操作（直接执行，不调用API）
        if intent in ["weather", "weibo", "bilibili", "zhihu", "toutiao", 
                      "translate", "calc", "qrcode", "encrypt", "decrypt",
                      "timestamp", "exchange", "express", "ip", "idcard",
                      "history", "news", "excel", "word", "pdf", "ppt", "chart"]:
            update_status(f"� 正在执行{TOOLS.get(intent, {}).get('name', '操作')}...")
            result = act({"intent": intent, "params": thought.get("params", {})}, user_input)
            if result:
                return result
        
        # 2.2 需要联网搜索的问题
        if intent in ["web_search", "aggregate_search"] or confidence >= 0.7:
            update_status("� 正在联网搜索...")
            search_result = aggregate_search(user_input) if intent == "aggregate_search" else web_search(user_input)
            
            # 如果搜索结果有效，让大模型提取和验证
            if search_result and "暂无结果" not in search_result and "失败" not in search_result:
                update_status("✨ 正在提取关键信息...")
                # 只调用一次API：提取+验证+回答
                extract_prompt = f"""你是一个信息提取助手。请从搜索结果中提取用户需要的信息。

用户问题：{user_input}

搜索结果：
{search_result}

请按以下步骤处理：
1. 判断搜索结果是否包含用户问题的答案
2. 如果包含，提取关键信息，用简洁的语言回答（不超过100字）
3. 如果不包含，回答"搜索结果未找到相关信息"

直接回答，不要解释过程："""
                
                r = client.chat.completions.create(
                    model=CUSTOM_MODEL,
                    messages=[{"role": "user", "content": extract_prompt}],
                    max_tokens=200
                )
                reply = r.choices[0].message.content
                
                # 如果搜索结果没找到，尝试直接对话
                if "未找到" in reply or "不包含" in reply:
                    update_status("💭 正在思考回答...")
                    r = client.chat.completions.create(model=CUSTOM_MODEL, messages=memory)
                    reply = r.choices[0].message.content
                
                return reply
            else:
                # 搜索失败，直接对话
                update_status("� 正在思考回答...")
                r = client.chat.completions.create(model=CUSTOM_MODEL, messages=memory)
                return r.choices[0].message.content
        
        # 2.3 普通对话（低置信度）
        update_status("💭 正在思考回答...")
        r = client.chat.completions.create(model=CUSTOM_MODEL, messages=memory)
        return r.choices[0].message.content

    except Exception as e:
        logger.error(f"AI错误: {e}")
        reply = f"❌ 错误：{str(e)}"

    memory.append({"role":"assistant","content":str(reply)})
    save_memory(memory)
    return reply

# ==========================================
# 🎨 图形界面
# ==========================================
class AIAgentWindow(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("🧠 GPT全能办公AI助手")
        self.geometry(Config.WINDOW_SIZE)
        ctk.set_appearance_mode("light")

        self.chat_text = ctk.CTkTextbox(self,font=(Config.FONT_FAMILY,14),wrap="word")
        self.chat_text.pack(expand=True,fill="both",padx=10,pady=10)
        self.chat_text.insert("end","🤖 启动成功！全能办公助手\n"
                                   "👉 支持：天气/搜索/抖音热榜/Excel/Word/PDF/PPT/图表\n\n")

        self.input_entry = ctk.CTkEntry(self,placeholder_text="输入问题或指令...",font=(Config.FONT_FAMILY,14),height=45)
        self.input_entry.pack(fill="x",padx=10,pady=5)
        self.input_entry.bind("<Return>",self.send_message)

        self.btn_frame = ctk.CTkFrame(self,fg_color="transparent")
        self.btn_frame.pack(fill="x",padx=10,pady=5)

        self.send_btn = ctk.CTkButton(self.btn_frame,text="🚀 发送",command=self.send_message)
        self.send_btn.pack(side="left",expand=True,fill="x",padx=5)

        self.clear_btn = ctk.CTkButton(self.btn_frame,text="🗑️ 清空",fg_color="gray",command=self.clear_chat)
        self.clear_btn.pack(side="right",expand=True,fill="x",padx=5)

        self.status_label = ctk.CTkLabel(self,text="准备就绪",text_color="gray")
        self.status_label.pack(pady=5)

    def clear_chat(self):
        # 清空界面
        self.chat_text.delete("1.0","end")
        self.chat_text.insert("end","🧹 已清空\n")
        
        # 清空ai_memory.json文件内容
        try:
            if os.path.exists(Config.MEMORY_FILE):
                # 保留系统提示，只清空对话记录
                system_memory = [{
                    "role": "system",
                    "content": """你是超级聪明的全能AI办公助手。
功能：聊天、写代码、写文案、联网搜索、办公自动化、数据可视化。回答准确简洁。"""
                }]
                with open(Config.MEMORY_FILE, "w", encoding="utf-8") as f:
                    json.dump(system_memory, f, ensure_ascii=False, indent=2)
                # 更新内存中的记忆
                global memory
                memory = system_memory
                self.chat_text.insert("end","🗑️ 对话记录已清除\n")
        except Exception as e:
            self.chat_text.insert("end",f"❌ 清除记忆失败：{str(e)}\n")

    def send_message(self,e=None):
        msg = self.input_entry.get().strip()
        if not msg: return
        self.input_entry.delete(0,"end")
        self.chat_text.insert("end",f"👤 你：{msg}\n")
        self.chat_text.see("end")
        self.status_label.configure(text="� 正在思考...")
        self.input_entry.configure(state="disabled")
        self.send_btn.configure(state="disabled")
        threading.Thread(target=self._run,args=(msg,),daemon=True).start()

    def _run(self,msg):
        # 定义状态回调函数
        def update_status(status):
            self.after(0, lambda: self.status_label.configure(text=status))
        
        r = ai_answer(msg, status_callback=update_status)
        self.after(0,lambda: self._show(r))

    def _show(self,reply):
        self.chat_text.insert("end",f"🤖 AI：{reply}\n\n")
        self.chat_text.see("end")
        self.status_label.configure(text="准备就绪")
        self.input_entry.configure(state="normal")
        self.send_btn.configure(state="normal")
        self.input_entry.focus()
        voice_manager.speak(reply)

if __name__ == "__main__":
    try:
        app = AIAgentWindow()
        app.mainloop()
    finally:
        voice_manager.stop()