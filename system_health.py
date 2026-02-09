# system_health.py - النسخة النهائية الموثوقة
# System Health Monitor with Guaranteed Notifications
import sys
sys.stdout.reconfigure(encoding='utf-8')

import psutil
from datetime import datetime
import time
import ctypes
import os
from config import CPU_LIMIT, MEMORY_LIMIT, DISK_LIMIT

def show_alert(title, message, alert_type="info"):
    """إظهار إنذار موثوق 100%"""
    try:
        # تحديد نوع الأيقونة
        icon_type = {
            "info": 0x40,      # أيقونة معلومات ℹ️
            "warning": 0x30,   # أيقونة تحذير ⚠️
            "error": 0x10      # أيقونة خطأ ❌
        }.get(alert_type, 0x40)
        
        # 1. MessageBox أكيد (سيظهر دائماً)
        ctypes.windll.user32.MessageBoxW(0, message, title, icon_type)
        
        # 2. جعل نافذة CMD تومض في taskbar
        hwnd = ctypes.windll.kernel32.GetConsoleWindow()
        if hwnd:
            ctypes.windll.user32.FlashWindow(hwnd, True)
        
        # 3. إصدار صوت مناسب
        sound_type = {
            "info": 0x40,      # صوت عادي
            "warning": 0x30,   # صوت تحذير
            "error": 0x10      # صوت خطأ
        }.get(alert_type, 0x40)
        ctypes.windll.user32.MessageBeep(sound_type)
        
        return True
    except Exception as e:
        print(f"⚠ Alert error: {e}")
        return False

def create_popup_vbs(title, message, duration=10):
    """إنشاء popup باستخدام VBS (يعمل على كل Windows)"""
    try:
        # تنظيف النص للـ VBS
        clean_message = message.replace('"', '""').replace("\n", " & vbCrLf & ")
        clean_title = title.replace('"', '""')
        
        vbs_code = f'''Set WshShell = WScript.CreateObject("WScript.Shell")
WshShell.Popup "{clean_message}", {duration}, "{clean_title}", 64
'''
        
        temp_file = "temp_popup.vbs"
        with open(temp_file, "w", encoding="utf-8") as f:
            f.write(vbs_code)
        
        # تشغيل الملف
        os.startfile(temp_file)
        
        # حذف الملف بعد ثانية
        time.sleep(1)
        try:
            os.remove(temp_file)
        except:
            pass
            
        return True
    except Exception as e:
        print(f"⚠ VBS Popup error: {e}")
        return False

def log_to_file(message, filename="system_health.log"):
    """تسجيل الرسائل في ملف"""
    try:
        with open(filename, "a", encoding="utf-8") as f:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            f.write(f"[{timestamp}] {message}\n")
        return True
    except Exception as e:
        print(f"⚠ Log error: {e}")
        return False

# ========== بدء المراقبة ==========
print("=" * 50)
print("🖥️  SYSTEM HEALTH MONITOR - Starting Check")
print("=" * 50)

# ========== جمع البيانات ==========
print("🔍 Collecting system data...")

cpu = psutil.cpu_percent(interval=1)
memory = psutil.virtual_memory().percent

# استخدام القرص الصحيح (C: على Windows)
try:
    disk = psutil.disk_usage('C:').percent
except:
    disk = psutil.disk_usage('/').percent

timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
log_message = f"CPU: {cpu}% | Memory: {memory}% | Disk: {disk}%"

print(f"⏰ Time: {timestamp}")
print(f"🔋 CPU: {cpu}%")
print(f"💾 Memory: {memory}%")
print(f"💿 Disk: {disk}%")

# ========== إظهار النتائج الرئيسية ==========
summary = f"""🖥️ SYSTEM HEALTH REPORT
─────────────────────────────
⏰ Check Time: {timestamp}
─────────────────────────────
🔋 CPU Usage: {cpu}% / {CPU_LIMIT}%
💾 Memory Usage: {memory}% / {MEMORY_LIMIT}%
💿 Disk Usage: {disk}% / {DISK_LIMIT}%
─────────────────────────────
📊 Status: {"⚠️ ALERTS DETECTED" if (cpu > CPU_LIMIT or memory > MEMORY_LIMIT or disk > DISK_LIMIT) else "✅ ALL SYSTEMS NORMAL"}
─────────────────────────────"""

print("\n" + summary)

# تسجيل في الملف
log_to_file(f"System Check: {log_message}", "health_log.txt")

# ========== إظهار MessageBox رئيسي ==========
show_alert(
    "System Health Monitor", 
    f"System Check Completed at {timestamp}\n\n" +
    f"CPU: {cpu}%\n" +
    f"Memory: {memory}%\n" +
    f"Disk: {disk}%\n\n" +
    f"All systems normal." if (cpu <= CPU_LIMIT and memory <= MEMORY_LIMIT and disk <= DISK_LIMIT) else "Check alerts above!",
    "info"
)

# ========== الإنذارات التفصيلية ==========
alerts = []
alert_details = []

if cpu > CPU_LIMIT:
    alert_msg = f"CPU usage is HIGH!\nCurrent: {cpu}%\nLimit: {CPU_LIMIT}%\n\nRecommendation:\n• Close unnecessary programs\n• Check for background processes"
    alerts.append("CPU")
    alert_details.append(f"CPU: {cpu}% > {CPU_LIMIT}%")
    show_alert("⚠️ CPU ALERT", alert_msg, "warning")

if memory > MEMORY_LIMIT:
    alert_msg = f"Memory usage is HIGH!\nCurrent: {memory}%\nLimit: {MEMORY_LIMIT}%\n\nRecommendation:\n• Close browser tabs\n• Restart heavy applications"
    alerts.append("Memory")
    alert_details.append(f"Memory: {memory}% > {MEMORY_LIMIT}%")
    show_alert("⚠️ MEMORY ALERT", alert_msg, "warning")

if disk > DISK_LIMIT:
    alert_msg = f"Disk usage is HIGH!\nCurrent: {disk}%\nLimit: {DISK_LIMIT}%\n\nRecommendation:\n• Delete temporary files\n• Clean downloads folder"
    alerts.append("Disk")
    alert_details.append(f"Disk: {disk}% > {DISK_LIMIT}%")
    show_alert("⚠️ DISK ALERT", alert_msg, "warning")

# ========== Popup إضافي باستخدام VBS ==========
if alerts:
    vbs_message = f"⚠️ SYSTEM ALERTS DETECTED!\n\n" + "\n".join(alert_details) + f"\n\nTime: {timestamp}"
    create_popup_vbs("🚨 System Alert", vbs_message, 15)
else:
    create_popup_vbs("✅ System Status", f"All systems normal!\n\n{timestamp}", 8)

# ========== التسجيل النهائي ==========
if alerts:
    log_to_file(f"ALERTS: {', '.join(alerts)} - Details: {' | '.join(alert_details)}", "alerts_log.txt")
    print(f"\n🚨 ALERTS DETECTED: {', '.join(alerts)}")
    for detail in alert_details:
        print(f"   ⚠️ {detail}")
else:
    print(f"\n✅ ALL SYSTEMS NORMAL")

# ========== تقرير النهاية ==========
print("\n" + "=" * 50)
print("📋 CHECK SUMMARY:")
print(f"   • Time: {timestamp}")
print(f"   • CPU: {cpu}% {'⚠️' if cpu > CPU_LIMIT else '✅'}")
print(f"   • Memory: {memory}% {'⚠️' if memory > MEMORY_LIMIT else '✅'}")
print(f"   • Disk: {disk}% {'⚠️' if disk > DISK_LIMIT else '✅'}")
print(f"   • Alerts: {len(alerts)} ({', '.join(alerts) if alerts else 'None'})")
print("=" * 50)

print(f"\n✅ System check completed successfully!")
print(f"📁 Logs saved to: health_log.txt" + (" and alerts_log.txt" if alerts else ""))

# ========== الانتظار قبل الإغلاق ==========
print("\n⏳ This window will close in 10 seconds...")
for i in range(10, 0, -1):
    print(f"   Closing in {i} seconds...", end='\r')
    time.sleep(1)

print("\n🎯 Program finished. Goodbye! 👋")