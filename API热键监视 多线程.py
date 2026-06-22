import ctypes
import time
import threading

def API热键监视(键位值):
    user32 = ctypes.WinDLL("user32", use_last_error=True)
    user32.GetAsyncKeyState.argtypes = [ctypes.c_int]
    user32.GetAsyncKeyState.restype = ctypes.c_short
    返回值 = user32.GetAsyncKeyState(键位值)
    return (返回值 & 0x8000) != 0  # 取最高位判断


def 线程_热键监视():
    while True:


        if API热键监视(65):  # A	0x41	65
            print("A被按下！")
            time.sleep(0.2)

        if API热键监视(66):  # B	0x42	66	
            print("B被按下！")
            time.sleep(0.2)



        time.sleep(0.01)


if __name__ == "__main__":
    监视线程 = threading.Thread(target=线程_热键监视, daemon=True)
    监视线程.start()
    while True:
        time.sleep(1)  # 主线程闲置，仅保持程序运行

""" 
A	0x41	65
B	0x42	66	
C	0x43	67	
D	0x44	68	
E	0x45	69
F	0x46	70	
G	0x47	71	
H	0x48	72	
I	0x49	73	
J	0x4A	74	
K	0x4B	75	
L	0x4C	76	
M	0x4D	77	
N	0x4E	78	
O	0x4F	79	
P	0x50	80	
Q	0x51	81	
R	0x52	82	
S	0x53	83	
T	0x54	84	
U	0x55	85	
V	0x56	86	
W	0x57	87
X	0x58	88	
Y	0x59	89	
Z	0x5A	90

0	0x30	48
1	0x31	49	
2	0x32	50	
3	0x33	51	
4	0x34	52	
5	0x35	53	
6	0x36	54	
7	0x37	55	
8	0x38	56	
9	0x39	57

F1	0x70	112	
F2	0x71	113	
F3	0x72	114	
F4	0x73	115	
F5	0x74	116	
F6	0x75	117	
F7	0x76	118	
F8	0x77	119	
F9	0x78	120	
F10	0x79	121
F11	0x7A	122	
F12	0x7B	123	

左 Shift	0xA0	160	区分左右键
右 Shift	0xA1	161	
左 Ctrl	0xA2	162	
右 Ctrl	0xA3	163	
左 Alt	0x12	18	也称 Menu 键
右 Alt	0xA4	164	部分键盘标注为 AltGr
空格键	0x20	32	游戏常用（跳跃 / 确认）
Enter（回车）	0x0D	13	小键盘回车同此码
Esc	0x1B	27	退出 / 取消
Tab	0x09	9	制表符
Caps Lock	0x14	20	大小写锁定
Backspace	0x08	8	退格键
Delete	0x2E	46	删除键
Insert	0x2D	45	插入键
Win 键（左）	0x5B	91	Windows 徽标键
Win 键（右）	0x5C	92	
Menu 键	0x5D	93	右键菜单键
Print Screen	0x2C	44	截图键
Scroll Lock	0x91	145	滚动锁定
Pause/Break	0x13	19	暂停键

上	0x26	38	方向键
下	0x28	40	
左	0x25	37	
右	0x27	39	
Home	0x24	36	回到行首
End	0x23	35	回到行尾
PageUp	0x21	33	上翻页
PageDn	0x22	34	下翻页

小键盘 0	0x60	96	与主键盘数字码不同
小键盘 1	0x61	97	
小键盘 2	0x62	98	
小键盘 3	0x63	99	
小键盘 4	0x64	100	
小键盘 5	0x65	101	
小键盘 6	0x66	102	
小键盘 7	0x67	103	
小键盘 8	0x68	104	
小键盘 9	0x69	105	
小键盘 +	0x6B	107	加号
小键盘 -	0x6D	109	减号
小键盘 *	0x6A	106	乘号
小键盘 /	0x6F	111	除号
小键盘.	0x6E	108	小数点
Num Lock	0x90	144	小键盘锁定 
"""