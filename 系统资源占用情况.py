import psutil
import GPUtil
import time
import os
""" 
python -m venv myenv
myenv\Scripts\python.exe -m pip install black pyinstaller psutil GPUtil -i https://pypi.tuna.tsinghua.edu.cn/simple/
myenv\Scripts\pyinstaller.exe -F -c Main.py
"""

def get_size(bytes, suffix="B"):
    # 将字节转换为可读格式
    factor = 1024
    for unit in ["", "K", "M", "G", "T", "P"]:
        if bytes < factor:
            return f"{bytes:.2f}{unit}{suffix}"
        bytes /= factor


def 取CPU信息(show_all_cores):
    print("\n" + "=" * 20 + "CPU" + "=" * 20)
    print(f"-> 总CPU使用率: {psutil.cpu_percent()} %")
    if show_all_cores:
        print(f"物理核心数: {psutil.cpu_count(logical=False)}")
        for i, percentage in enumerate(psutil.cpu_percent(percpu=True, interval=1)):
            print(f"核心 {i} 使用率: {percentage} %")


def 取显卡信息():
    print(f"\n" + "=" * 20 + "显卡" + "=" * 20)
    gpus = GPUtil.getGPUs()
    for gpu in gpus:
        print(f"{gpu.name}")
        print(f"-> 使用率: {gpu.load*100} %")
        print(
            f"显存: {gpu.memoryUsed} MB / {gpu.memoryTotal} MB  占用率: {gpu.memoryUtil*100} %"
        )
        print(f"温度: {gpu.temperature} °C")


def 取内存信息():
    print("\n" + "=" * 20 + "内存" + "=" * 20)
    svmem = psutil.virtual_memory()
    print(f"-> 内存占用率: {svmem.percent}%")
    print(f"总内存: {get_size(svmem.total)}")
    print(f"可用: {get_size(svmem.available)}")
    print(f"已用: {get_size(svmem.used)}")


def 控制台_清屏():
    os.system("cls" if os.name == "nt" else "clear")


def main():
    print("\n是否输出CPU各核心占用? (Y/N)")
    show_all_cores = input().upper() == "Y"
    print("循环检测时长(秒): ")
    interval = int(input())
    while True:
        控制台_清屏()
        取CPU信息(show_all_cores)
        取显卡信息()
        取内存信息()
        time.sleep(interval)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n监控程序已退出")
