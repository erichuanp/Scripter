import os
import time
import logging
import keyboard
from pynput.mouse import Controller as MouseController

logger = logging.getLogger('Grabber')
logger.setLevel(logging.INFO)
if not logger.handlers:
    formatter = logging.Formatter('%(asctime)s - [%(name)s] - %(levelname)s - %(message)s')
    handler = logging.StreamHandler()
    handler.setFormatter(formatter)
    logger.addHandler(handler)

class Grabber:
    def __init__(self):
        self.mouse = MouseController()
        self.running = True
        self.slots = [(0, 0) for _ in range(5)]
        self.exit_flag = False
        
    def start(self):
        logger.info("坐标抓取器已启动")
        logger.info("按下 Ctrl+Alt+[1-5] 将当前鼠标位置保存到对应槽位")
        logger.info("按下 Ctrl+Alt+S 结束抓取")
        
        self.show_slots()
        
        keyboard.add_hotkey('ctrl+alt+1', lambda: self.save_position_to_slot(0))
        keyboard.add_hotkey('ctrl+alt+2', lambda: self.save_position_to_slot(1))
        keyboard.add_hotkey('ctrl+alt+3', lambda: self.save_position_to_slot(2))
        keyboard.add_hotkey('ctrl+alt+4', lambda: self.save_position_to_slot(3))
        keyboard.add_hotkey('ctrl+alt+5', lambda: self.save_position_to_slot(4))
        keyboard.add_hotkey('ctrl+alt+s', self.end_grabbing)
        
        try:
            while not self.exit_flag:
                if not self.running:
                    self.handle_save_inquiry()
                    self.exit_flag = True
                time.sleep(0.1)
        except KeyboardInterrupt:
            self.exit_flag = True
        finally:
            try:
                keyboard.unhook_all()
            except Exception as e:
                logger.error(f"解除热键绑定出错: {str(e)}")
    
    def save_position_to_slot(self, slot_index):
        position = self.mouse.position
        self.slots[slot_index] = position
        logger.info(f"已保存坐标到槽位 {slot_index+1}: {position}")
        self.show_slots()
    
    def show_slots(self):
        print("\n当前槽位坐标:")
        for i, pos in enumerate(self.slots):
            print(f"槽位 {i+1}: {pos}")
    
    def end_grabbing(self):
        self.running = False
        logger.info("抓取已结束")
        self.show_slots()
        
        try:
            keyboard.remove_hotkey('ctrl+alt+1')
            keyboard.remove_hotkey('ctrl+alt+2')
            keyboard.remove_hotkey('ctrl+alt+3')
            keyboard.remove_hotkey('ctrl+alt+4')
            keyboard.remove_hotkey('ctrl+alt+5')
        except Exception as e:
            logger.error(f"解除部分热键绑定出错: {str(e)}")
    
    def handle_save_inquiry(self):
        try:
            keyboard.unhook_all()
        except Exception as e:
            logger.error(f"解除热键绑定出错: {str(e)}")
        
        print("\n是否保存坐标? (y/n)")
        save = input().lower().strip()
        
        if save == 'y':
            self.save_coordinates()
        else:
            logger.info("坐标未保存")
    
    def save_coordinates(self):
        print("请输入保存的文件名.scp:")
        filename = input().strip()
        if not filename:
            logger.warning("文件名不能为空")
            return
        
        scripts_dir = "scripts"
        if not os.path.exists(scripts_dir):
            try:
                os.makedirs(scripts_dir)
                logger.info(f"创建目录: {scripts_dir}")
            except Exception as e:
                logger.error(f"创建目录失败: {str(e)}")
                return
        filepath = os.path.join(scripts_dir, f"{filename}.scp")
        coords_str = ""
        for pos in self.slots:
            coords_str += f"({pos[0]}, {pos[1]})"
        
        try:
            if os.path.exists(filepath):
                with open(filepath, 'r', encoding='utf-8') as file:
                    lines = file.readlines()
                if lines and any(all(c in lines[0] for c in ['(', ')', ',']) for _ in range(5)):
                    lines[0] = coords_str + '\n'
                else:
                    lines.insert(0, coords_str + '\n')
                with open(filepath, 'w', encoding='utf-8') as file:
                    file.writelines(lines)
            else:
                with open(filepath, 'w', encoding='utf-8') as file:
                    file.write(coords_str + '\n')
            
            logger.info(f"坐标已保存到文件: {filepath}")
        
        except Exception as e:
            logger.error(f"保存坐标出错: {str(e)}")


def main():
    grabber = Grabber()
    grabber.start()


if __name__ == "__main__":
    main()