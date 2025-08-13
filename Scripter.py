import time
import logging
from pynput.keyboard import Key, Controller as KeyboardController
from pynput.mouse import Button, Controller as MouseController

logger = logging.getLogger('Scripter')
logger.setLevel(logging.INFO)
if not logger.handlers:
    formatter = logging.Formatter('%(asctime)s - [%(name)s] - %(levelname)s - %(message)s')
    handler = logging.StreamHandler()
    handler.setFormatter(formatter)
    logger.addHandler(handler)

class Scripter:
    def __init__(self):
        self.keyboard = KeyboardController()
        self.mouse = MouseController()
        
        self.special_keys = {
            'alt': Key.alt,
            'lalt': Key.alt_l,
            'ralt': Key.alt_r,
            'back': Key.backspace,
            'caps': Key.caps_lock,
            'ctrl': Key.ctrl,
            'lctrl': Key.ctrl_l,
            'rctrl': Key.ctrl_r,
            'del': Key.delete,
            'down': Key.down,
            'end': Key.end,
            'enter': Key.enter,
            'esc': Key.esc,
            'f1': Key.f1,
            'f2': Key.f2,
            'f3': Key.f3,
            'f4': Key.f4,
            'f5': Key.f5,
            'f6': Key.f6,
            'f7': Key.f7,
            'f8': Key.f8,
            'f9': Key.f9,
            'f10': Key.f10,
            'f11': Key.f11,
            'f12': Key.f12,
            'home': Key.home,
            'insert': Key.insert,
            'left': Key.left,
            'pdown': Key.page_down,
            'pup': Key.page_up,
            'pause': Key.pause,
            'right': Key.right,
            'shift': Key.shift,
            'lshift': Key.shift_l,
            'rshift': Key.shift_r,
            'space': Key.space,
            'tab': Key.tab,
            'up': Key.up
        }
        
    def _get_keys(self, key):
        if isinstance(key, str) and key.lower() in self.special_keys:
            return self.special_keys[key.lower()]
        return key
    
    def press(self, keystr, duration=50):
        key = self._get_keys(keystr)
        self.keyboard.press(key)
        time.sleep(duration / 1000.0)
        self.keyboard.release(key)
        logger.info(f"按下按键: {keystr} {duration} 毫秒")
    
    def type(self, text):
        for char in text:
            char = self._get_keys(char)
            self.keyboard.press(char)
            self.keyboard.release(char)
        logger.info(f"输入文本: {text}")
    
    def move(self, x, y):
        self.mouse.position = (x, y)
        logger.info(f"移动鼠标到: ({x}, {y})")
    
    def lclick(self, num=1):
        self.mouse.click(Button.left, num)
        logger.info(f"点击鼠标: 左键 {num} 次")
    
    def rclick(self, num=1):
        self.mouse.click(Button.right, num)
        logger.info(f"点击鼠标: 右键 {num} 次")
    
    def mpress(self, key=0, duration=50):
        button = Button.left if key == 0 else Button.right
        buttonstr = '左键' if key == 0 else '右键'
        self.mouse.press(button)
        time.sleep(duration / 1000.0)
        self.mouse.release(button)
        logger.info(f"按住鼠标: {buttonstr} {duration} 毫秒")
    
    def wait(self, duration):
        time.sleep(duration / 1000.0)
        logger.info(f"等待: {duration} 毫秒")