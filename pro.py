import sensor, image, time, lcd
from fpioa_manager import fm
from machine import Timer, PWM, UART
import gc, sys

# ================================== 串口初始化 ================================== #
# 使用USB虚拟串口 (连电脑的那个Type-C口), 通过 sys.stdin / sys.stdout 收发

# 尝试导入 uselect (非阻塞IO)
try:
    import uselect
    _HAS_USELECT = True
except ImportError:
    _HAS_USELECT = False

def uart_write(msg):
    sys.stdout.write(msg)

def uart_readline():
    """非阻塞读取一行"""
    if _HAS_USELECT:
        # 使用 uselect 检查是否有数据
        spoll = uselect.poll()
        spoll.register(sys.stdin, uselect.POLLIN)
        res = spoll.poll(0)  # 立即返回, 不等待
        spoll.unregister(sys.stdin)
        if res:
            return sys.stdin.readline()
        return None
    else:
        # 回退: 逐字符非阻塞读取 (stm.read(1)在无数据时返回None或'')
        line = ""
        while True:
            ch = sys.stdin.read(1)
            if not ch:
                return line if line else None
            if ch in ('\n', '\r'):
                if line:
                    return line
                continue
            line += ch

# ================================== 电机PWM设置 ================================== #
tim1 = Timer(Timer.TIMER0, Timer.CHANNEL0, mode=Timer.MODE_PWM)
PWM1 = PWM(tim1, freq=500000, duty=50, pin=21)
tim2 = Timer(Timer.TIMER0, Timer.CHANNEL1, mode=Timer.MODE_PWM)
PWM2 = PWM(tim2, freq=500000, duty=50, pin=22)
tim3 = Timer(Timer.TIMER0, Timer.CHANNEL2, mode=Timer.MODE_PWM)
PWM3 = PWM(tim3, freq=500000, duty=50, pin=23)
tim4 = Timer(Timer.TIMER0, Timer.CHANNEL3, mode=Timer.MODE_PWM)
PWM4 = PWM(tim4, freq=500000, duty=50, pin=24)
tim5 = Timer(Timer.TIMER1, Timer.CHANNEL0, mode=Timer.MODE_PWM)
PWM5 = PWM(tim5, freq=500000, duty=50, pin=15)
tim6 = Timer(Timer.TIMER1, Timer.CHANNEL1, mode=Timer.MODE_PWM)
PWM6 = PWM(tim6, freq=500000, duty=50, pin=32)
tim7 = Timer(Timer.TIMER1, Timer.CHANNEL2, mode=Timer.MODE_PWM)
PWM7 = PWM(tim7, freq=500000, duty=50, pin=14)
tim8 = Timer(Timer.TIMER1, Timer.CHANNEL3, mode=Timer.MODE_PWM)
PWM8 = PWM(tim8, freq=500000, duty=50, pin=13)

# ================================== 电机控制函数 ================================== #
def car_stop():
    """停车"""
    PWM1.duty(0); PWM2.duty(0); PWM3.duty(0); PWM4.duty(0)
    PWM5.duty(0); PWM6.duty(0); PWM7.duty(0); PWM8.duty(0)

def car_forward(Motor_A, Motor_B, Motor_C, Motor_D):
    PWM1.duty(0)
    PWM2.duty(Motor_A)
    PWM3.duty(0)
    PWM4.duty(Motor_B)
    PWM5.duty(0)
    PWM6.duty(Motor_C)
    PWM7.duty(0)
    PWM8.duty(Motor_D)

def car_backward(Motor_A, Motor_B, Motor_C, Motor_D):
    PWM1.duty(Motor_A)
    PWM2.duty(0)
    PWM3.duty(Motor_B)
    PWM4.duty(0)
    PWM5.duty(Motor_C)
    PWM6.duty(0)
    PWM7.duty(Motor_D)
    PWM8.duty(0)

def car_turn_left(Motor_A, Motor_B, Motor_C, Motor_D):
    PWM1.duty(Motor_A)
    PWM2.duty(0)
    PWM3.duty(0)
    PWM4.duty(Motor_B)
    PWM5.duty(Motor_C)
    PWM6.duty(0)
    PWM7.duty(0)
    PWM8.duty(Motor_D)

def car_turn_right(Motor_A, Motor_B, Motor_C, Motor_D):
    PWM1.duty(0)
    PWM2.duty(Motor_A)
    PWM3.duty(Motor_B)
    PWM4.duty(0)
    PWM5.duty(0)
    PWM6.duty(Motor_C)
    PWM7.duty(Motor_D)
    PWM8.duty(0)

def car_left(Motor_A, Motor_B, Motor_C, Motor_D):
    PWM1.duty(Motor_A)
    PWM2.duty(0)
    PWM3.duty(0)
    PWM4.duty(Motor_B)
    PWM5.duty(0)
    PWM6.duty(Motor_C)
    PWM7.duty(Motor_D)
    PWM8.duty(0)

def car_right(Motor_A, Motor_B, Motor_C, Motor_D):
    PWM1.duty(0)
    PWM2.duty(Motor_A)
    PWM3.duty(Motor_B)
    PWM4.duty(0)
    PWM5.duty(Motor_C)
    PWM6.duty(0)
    PWM7.duty(0)
    PWM8.duty(Motor_D)

# ===================== REPL快捷函数(可在>>>下直接调用) ===================== #
def forward(speed, duration=0):
    """前进: forward(速度, 秒数)  例: forward(10, 2)"""
    car_forward(speed, speed, speed, speed)
    if duration > 0:
        time.sleep(duration)
        car_stop()
    print("forward done")

def backward(speed, duration=0):
    """后退: backward(速度, 秒数)"""
    car_backward(speed, speed, speed, speed)
    if duration > 0:
        time.sleep(duration)
        car_stop()
    print("backward done")

def left(speed, duration=0):
    """左移"""
    car_left(speed, speed, speed, speed)
    if duration > 0:
        time.sleep(duration)
        car_stop()
    print("left done")

def right(speed, duration=0):
    """右移"""
    car_right(speed, speed, speed, speed)
    if duration > 0:
        time.sleep(duration)
        car_stop()
    print("right done")

def turn_left(speed, duration=0):
    """左转"""
    car_turn_left(speed, speed, speed, speed)
    if duration > 0:
        time.sleep(duration)
        car_stop()
    print("turn_left done")

def turn_right(speed, duration=0):
    """右转"""
    car_turn_right(speed, speed, speed, speed)
    if duration > 0:
        time.sleep(duration)
        car_stop()
    print("turn_right done")

def stop():
    """停车"""
    car_stop()
    print("stopped")

# ===================== 机械臂REPL快捷函数 ===================== #
def arm_turn(angle):
    """底座旋转: arm_turn(角度)  例: arm_turn(30) 右转30度"""
    Servo_1(angle)
    print("arm turn ->", angle)

def arm_lift(angle):
    """大臂升降: arm_lift(角度)  例: arm_lift(30) 降低, arm_lift(55) 抬起"""
    Servo_2(angle)
    print("arm lift ->", angle)

def arm_reach(angle):
    """小臂伸缩: arm_reach(角度)  例: arm_reach(30) 前伸, arm_reach(-40) 回收"""
    Servo_3(angle)
    print("arm reach ->", angle)

def grip(angle=15):
    """爪子闭合抓取: grip() 或 grip(角度)"""
    Servo_4(angle)
    print("grip ->", angle)

def release(angle=-30):
    """爪子张开释放: release() 或 release(角度)"""
    Servo_4(angle)
    print("release ->", angle)

def arm_grab():
    """完整抓取动作序列"""
    print("grabbing...")
    Servo_3(0)      # 小臂归中
    Servo_2(-15)    # 大臂下压
    Servo_3(50)     # 小臂前伸
    Servo_4(15)     # 爪子闭合
    print("gripped!")
    Servo_2(50)     # 大臂抬起
    Servo_3(-40)    # 小臂回收
    Servo_1(3)      # 底座归中
    print("grabbed and lifted!")

def arm_put():
    """完整放置+释放序列"""
    print("putting...")
    Servo_3(0)      # 小臂归中
    Servo_2(-15)    # 大臂下压
    Servo_3(50)     # 小臂前伸
    Servo_4(-30)    # 爪子张开释放
    print("released!")
    Servo_2(50)     # 大臂抬起
    Servo_3(-40)    # 小臂回收
    Servo_1(3)      # 底座归中
    print("put done!")

def arm_reset():
    """机械臂归位"""
    Servo_1(3)
    Servo_2(55)
    Servo_3(-40)
    Servo_4(-30)
    print("arm reset done")

# ================================== 舵机PWM设置 ================================== #
last_angle_1 = 1
last_angle_2 = 1
last_angle_3 = 1
last_angle_4 = 1

Servo1_tim = Timer(Timer.TIMER2, Timer.CHANNEL0, mode=Timer.MODE_PWM)
S1 = PWM(Servo1_tim, freq=50, duty=0, pin=12)
Servo2_tim = Timer(Timer.TIMER2, Timer.CHANNEL1, mode=Timer.MODE_PWM)
S2 = PWM(Servo2_tim, freq=50, duty=0, pin=11)
Servo3_tim = Timer(Timer.TIMER2, Timer.CHANNEL2, mode=Timer.MODE_PWM)
S3 = PWM(Servo3_tim, freq=50, duty=0, pin=10)
Servo4_tim = Timer(Timer.TIMER2, Timer.CHANNEL3, mode=Timer.MODE_PWM)
S4 = PWM(Servo4_tim, freq=50, duty=0, pin=3)

def Servo_1(angle):
    global last_angle_1
    if angle == last_angle_1:
        return
    step = 1 if last_angle_1 < angle else -1
    for i in range(last_angle_1 + step, angle + step, step):
        S1.duty((i + 90) / 180.0 * 10 + 2.5)
        time.sleep(0.03)
    last_angle_1 = angle

def Servo_2(angle):
    global last_angle_2
    if angle == last_angle_2:
        return
    step = 1 if last_angle_2 < angle else -1
    for i in range(last_angle_2 + step, angle + step, step):
        S2.duty((i + 90) / 180.0 * 10 + 2.5)
        time.sleep(0.03)
    last_angle_2 = angle

def Servo_3(angle):
    global last_angle_3
    if angle == last_angle_3:
        return
    step = 1 if last_angle_3 < angle else -1
    for i in range(last_angle_3 + step, angle + step, step):
        S3.duty((i + 90) / 180.0 * 10 + 2.5)
        time.sleep(0.03)
    last_angle_3 = angle

def Servo_4(angle):
    global last_angle_4
    if angle == last_angle_4:
        return
    step = 1 if last_angle_4 < angle else -1
    for i in range(last_angle_4 + step, angle + step, step):
        S4.duty((i + 90) / 180.0 * 10 + 2.5)
        time.sleep(0.03)
    last_angle_4 = angle

def servo_reset():
    """舵机归位"""
    Servo_1(3)
    Servo_2(55)
    Servo_3(-40)
    Servo_4(-30)

# ================================== 摄像头初始化 ================================== #
lcd.init()
sensor.reset()
sensor.set_hmirror(1)
sensor.set_pixformat(sensor.RGB565)
sensor.set_framesize(sensor.QVGA)
clock = time.clock()

# ================================== 色块阈值 ================================== #
red_threshold     = (0, 100, 22, 127, -27, 127)
green_threshold   = (15, 76, -128, -11, -128, 127)
blue_threshold    = (17, 68, -12, 31, -60, -13)
yellow_threshold  = (93, 51, -128, 127, 26, 82)
pink_threshold    = (54, 13, 22, 71, 49, 22)
black_threshold   = (0, 58, -128, 127, -128, 127)
white_threshold   = (100, 95, -128, 127, -128, 127)

# ================================== 串口命令解析 ================================== #
def parse_command(cmd_str):
    """
    解析串口指令, 支持格式:
      forward(speed, time)    - 前进, 例: forward(10,2)  速度10前进2秒
      backward(speed, time)   - 后退, 例: backward(10,2)
      left(speed, time)       - 左移, 例: left(10,2)
      right(speed, time)      - 右移, 例: right(10,2)
      turn_left(speed, time)  - 左转, 例: turn_left(10,2)
      turn_right(speed, time) - 右转, 例: turn_right(10,2)
      stop                    - 停车
      servo(no, angle)        - 舵机控制, 例: servo(1,30)
      find(color)             - 识别色块, 例: find(red)
    """
    cmd_str = cmd_str.strip()
    if not cmd_str:
        return

    # 去掉括号并分割
    if '(' in cmd_str and ')' in cmd_str:
        name = cmd_str[:cmd_str.index('(')]
        args_str = cmd_str[cmd_str.index('(') + 1:cmd_str.rindex(')')]
        args = [x.strip() for x in args_str.split(',') if x.strip()]
    else:
        name = cmd_str
        args = []

    print("[CMD]", cmd_str)  # 回显指令

    if name == 'forward':
        speed = int(args[0]) if len(args) >= 1 else 50
        duration = float(args[1]) if len(args) >= 2 else 0
        car_forward(speed, speed, speed, speed)
        if duration > 0:
            time.sleep(duration)
            car_stop()
        uart_write("OK forward speed={} time={}s\n".format(speed, duration))

    elif name == 'backward':
        speed = int(args[0]) if len(args) >= 1 else 50
        duration = float(args[1]) if len(args) >= 2 else 0
        car_backward(speed, speed, speed, speed)
        if duration > 0:
            time.sleep(duration)
            car_stop()
        uart_write("OK backward speed={} time={}s\n".format(speed, duration))

    elif name == 'left':
        speed = int(args[0]) if len(args) >= 1 else 50
        duration = float(args[1]) if len(args) >= 2 else 0
        car_left(speed, speed, speed, speed)
        if duration > 0:
            time.sleep(duration)
            car_stop()
        uart_write("OK left speed={} time={}s\n".format(speed, duration))

    elif name == 'right':
        speed = int(args[0]) if len(args) >= 1 else 50
        duration = float(args[1]) if len(args) >= 2 else 0
        car_right(speed, speed, speed, speed)
        if duration > 0:
            time.sleep(duration)
            car_stop()
        uart_write("OK right speed={} time={}s\n".format(speed, duration))

    elif name == 'turn_left':
        speed = int(args[0]) if len(args) >= 1 else 50
        duration = float(args[1]) if len(args) >= 2 else 0
        car_turn_left(speed, speed, speed, speed)
        if duration > 0:
            time.sleep(duration)
            car_stop()
        uart_write("OK turn_left speed={} time={}s\n".format(speed, duration))

    elif name == 'turn_right':
        speed = int(args[0]) if len(args) >= 1 else 50
        duration = float(args[1]) if len(args) >= 2 else 0
        car_turn_right(speed, speed, speed, speed)
        if duration > 0:
            time.sleep(duration)
            car_stop()
        uart_write("OK turn_right speed={} time={}s\n".format(speed, duration))

    elif name == 'stop':
        car_stop()
        uart_write("OK stopped\n")

    elif name == 'servo':
        no = int(args[0]) if len(args) >= 1 else 1
        angle = int(args[1]) if len(args) >= 2 else 0
        if no == 1:
            Servo_1(angle)
        elif no == 2:
            Servo_2(angle)
        elif no == 3:
            Servo_3(angle)
        elif no == 4:
            Servo_4(angle)
        uart_write("OK servo{}={}\n".format(no, angle))

    elif name == 'arm_turn':
        angle = int(args[0]) if len(args) >= 1 else 0
        Servo_1(angle)
        uart_write("OK arm_turn={}\n".format(angle))

    elif name == 'arm_lift':
        angle = int(args[0]) if len(args) >= 1 else 55
        Servo_2(angle)
        uart_write("OK arm_lift={}\n".format(angle))

    elif name == 'arm_reach':
        angle = int(args[0]) if len(args) >= 1 else 0
        Servo_3(angle)
        uart_write("OK arm_reach={}\n".format(angle))

    elif name == 'grip':
        angle = int(args[0]) if len(args) >= 1 else 15
        Servo_4(angle)
        uart_write("OK grip={}\n".format(angle))

    elif name == 'release':
        angle = int(args[0]) if len(args) >= 1 else -30
        Servo_4(angle)
        uart_write("OK release={}\n".format(angle))

    elif name == 'grab':
        arm_grab()
        uart_write("OK grab done\n")

    elif name == 'put':
        arm_put()
        uart_write("OK put done\n")

    elif name == 'arm_reset':
        arm_reset()
        uart_write("OK arm_reset\n")

    elif name == 'servo_reset':
        servo_reset()
        uart_write("OK servo_reset\n")

    elif name == 'find':
        color = args[0].lower() if len(args) >= 1 else 'red'
        threshold_map = {
            'red': red_threshold, 'green': green_threshold, 'blue': blue_threshold,
            'yellow': yellow_threshold, 'pink': pink_threshold,
            'black': black_threshold, 'white': white_threshold
        }
        th = threshold_map.get(color, red_threshold)
        img = sensor.snapshot()
        blobs = img.find_blobs([th], area_threshold=100)
        if blobs:
            b = max(blobs, key=lambda x: x[4])  # 取最大色块
            img.draw_rectangle(b[0:4], color=(255, 255, 0))
            img.draw_cross(b[5], b[6], color=(255, 255, 0))
            lcd.display(img)
            uart_write("OK find {} cx={} cy={} pixels={}\n".format(
                color, b[5], b[6], b[4]))
        else:
            lcd.display(img)
            uart_write("OK find {} none\n".format(color))

    elif name == 'help':
        uart_write("=== Movement ===\r\n")
        uart_write("  forward(s,t)  backward(s,t)\r\n")
        uart_write("  left(s,t)     right(s,t)\r\n")
        uart_write("  turn_left(s,t) turn_right(s,t)\r\n")
        uart_write("  stop\r\n")
        uart_write("=== Arm ===\r\n")
        uart_write("  arm_turn(a)  arm_lift(a)  arm_reach(a)\r\n")
        uart_write("  grip(a)      release(a)\r\n")
        uart_write("  grab         put          arm_reset\r\n")
        uart_write("=== Other ===\r\n")
        uart_write("  servo(n,a)   find(color)\r\n")

    else:
        uart_write("ERR unknown command: {}\r\n".format(cmd_str))


# ================================== 主循环 ================================== #
# 初始化: 停车 + 舵机归位
car_stop()
lcd.draw_string(10, 10, "Robot Ready!", lcd.GREEN, lcd.BLACK)
servo_reset()

uart_write("Maixduino Robot Ready!\r\n")
uart_write("Input command, e.g.: forward(10,2)\r\n")

while True:
    clock.tick()

    # ---------- 串口接收 ---------- #
    line = uart_readline()
    if line is not None:
        cmd = line.strip()
        if cmd:
            lcd.draw_string(10, 70, "CMD:" + cmd[:20], lcd.YELLOW, lcd.BLACK)
            parse_command(cmd)

    # ---------- 摄像头预览 ---------- #
    img = sensor.snapshot()
    lcd.display(img)

    gc.collect()
