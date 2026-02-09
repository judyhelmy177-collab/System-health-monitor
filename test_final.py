# test_final.py
from win10toast import ToastNotifier
import time

toaster = ToastNotifier()
print("📢 Sending test notification...")

toaster.show_toast(
    "System Health Monitor TEST",
    "🎉 Congratulations!\nNotifications are working!",
    duration=8,
    threaded=False  # علشان نعرف إذا اتعرضت
)

print("✅ Test completed. Check your screen!")
time.sleep(2)