import os
import time
import logging
import keyboard
from pynput.mouse import Controller as MouseController

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class Grabber:
    def __init__(self):
        self.mouse = MouseController()
        self.running = True
        self.slots = [(0, 0) for _ in range(5)]  # 5个槽位，初始坐标为(0, 0)
        self.exit_flag = False  # 新增标志，用于控制完全退出
        
    def start(self):
        """开始监听键盘事件"""
        logging.info("坐标抓取器已启动")
        logging.info("按下 Ctrl+Alt+[1-5] 将当前鼠标位置保存到对应槽位")
        logging.info("按下 Ctrl+Alt+S 结束抓取")
        
        # 显示当前槽位状态
        self.show_slots()
        
        # 注册热键
        keyboard.add_hotkey('ctrl+alt+1', lambda: self.save_position_to_slot(0))
        keyboard.add_hotkey('ctrl+alt+2', lambda: self.save_position_to_slot(1))
        keyboard.add_hotkey('ctrl+alt+3', lambda: self.save_position_to_slot(2))
        keyboard.add_hotkey('ctrl+alt+4', lambda: self.save_position_to_slot(3))
        keyboard.add_hotkey('ctrl+alt+5', lambda: self.save_position_to_slot(4))
        keyboard.add_hotkey('ctrl+alt+s', self.end_grabbing)
        
        # 主循环
        try:
            # 使用两个标志：running用于停止监听，exit_flag用于完全退出
            while not self.exit_flag:
                if not self.running:
                    # 如果停止监听但还没退出，处理保存询问
                    self.handle_save_inquiry()
                    self.exit_flag = True  # 完成保存询问后设置退出标志
                time.sleep(0.1)
        except KeyboardInterrupt:
            self.exit_flag = True
        finally:
            # 确保解除所有热键绑定
            try:
                keyboard.unhook_all()
            except Exception as e:
                logging.error(f"解除热键绑定出错: {str(e)}")
    
    def save_position_to_slot(self, slot_index):
        """保存当前鼠标位置到指定槽位"""
        position = self.mouse.position
        self.slots[slot_index] = position
        logging.info(f"已保存坐标到槽位 {slot_index+1}: {position}")
        self.show_slots()
    
    def show_slots(self):
        """显示所有槽位的坐标"""
        print("\n当前槽位坐标:")
        for i, pos in enumerate(self.slots):
            print(f"槽位 {i+1}: {pos}")
    
    def end_grabbing(self):
        """结束抓取"""
        self.running = False
        logging.info("抓取已结束")
        self.show_slots()
        
        # 解除热键绑定，但保留主循环运行以处理保存询问
        try:
            # 只解除数字键的热键，保留ctrl+alt+s以防万一
            keyboard.remove_hotkey('ctrl+alt+1')
            keyboard.remove_hotkey('ctrl+alt+2')
            keyboard.remove_hotkey('ctrl+alt+3')
            keyboard.remove_hotkey('ctrl+alt+4')
            keyboard.remove_hotkey('ctrl+alt+5')
        except Exception as e:
            logging.error(f"解除部分热键绑定出错: {str(e)}")
    
    def handle_save_inquiry(self):
        """处理保存询问"""
        # 确保完全解除所有热键绑定
        try:
            keyboard.unhook_all()
        except Exception as e:
            logging.error(f"解除热键绑定出错: {str(e)}")
        
        # 询问是否保存坐标
        print("\n是否保存坐标? (y/n)")
        save = input().lower().strip()
        
        if save == 'y':
            self.save_coordinates()
        else:
            logging.info("坐标未保存")
    
    def save_coordinates(self):
        """保存坐标到SCP文件"""
        # 获取文件名
        print("请输入保存的文件名.scp:")
        filename = input().strip()
        if not filename:
            logging.warning("文件名不能为空")
            return
        
        # 确保scripts目录存在
        scripts_dir = "scripts"
        if not os.path.exists(scripts_dir):
            try:
                os.makedirs(scripts_dir)
                logging.info(f"创建目录: {scripts_dir}")
            except Exception as e:
                logging.error(f"创建目录失败: {str(e)}")
                return
        
        filepath = os.path.join(scripts_dir, f"{filename}.scp")
        
        # 格式化坐标字符串 - 新格式: (x1, y1)(x2, y2)(x3, y3)(x4, y4)(x5, y5)
        coords_str = ""
        for pos in self.slots:
            coords_str += f"({pos[0]}, {pos[1]})"
        
        try:
            # 检查文件是否已存在
            if os.path.exists(filepath):
                # 读取现有文件内容
                with open(filepath, 'r', encoding='utf-8') as file:
                    lines = file.readlines()
                
                # 检查第一行是否已有坐标格式
                if lines and any(all(c in lines[0] for c in ['(', ')', ',']) for _ in range(5)):
                    # 替换第一行
                    lines[0] = coords_str + '\n'
                else:
                    # 在文件开头添加坐标行
                    lines.insert(0, coords_str + '\n')
                
                # 写回文件
                with open(filepath, 'w', encoding='utf-8') as file:
                    file.writelines(lines)
            else:
                # 创建新文件
                with open(filepath, 'w', encoding='utf-8') as file:
                    file.write(coords_str + '\n')
            
            logging.info(f"坐标已保存到文件: {filepath}")
        
        except Exception as e:
            logging.error(f"保存坐标出错: {str(e)}")


def main():
    grabber = Grabber()
    grabber.start()


if __name__ == "__main__":
    main()