import os
import sys
import logging
from Scripter import Scripter

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class ScriptReader:
    def __init__(self):
        self.scp = Scripter()
        self.commands = {
            'press': self._handle_press,
            'type': self._handle_type,
            'move': self._handle_move,
            'lclick': self._handle_lclick,
            'rclick': self._handle_rclick,
            'mpress': self._handle_mpress,
            'wait': self._handle_wait
        }
    
    def _validate_press(self, args, line_num):
        if len(args) < 1:
            return f"第 {line_num} 行: press 命令至少需要一个按键参数"
        
        # 如果有第二个参数，确保它是一个整数
        if len(args) > 1:
            try:
                int(args[1])
            except ValueError:
                return f"第 {line_num} 行: press 命令的持续时间必须是整数"
        
        return None
    
    def _validate_type(self, args, line_num):
        if len(args) < 1:
            return f"第 {line_num} 行: type 命令需要一个文本参数"
        return None
    
    def _validate_move(self, args, line_num):
        if len(args) < 2:
            return f"第 {line_num} 行: move 命令需要 x 和 y 坐标参数"
        
        try:
            int(args[0])
            int(args[1])
        except ValueError:
            return f"第 {line_num} 行: move 命令的坐标必须是整数"
        
        return None
    
    def _validate_lclick(self, args, line_num):
        if args:
            try:
                int(args[0])
            except ValueError:
                return f"第 {line_num} 行: lclick 命令的点击次数必须是整数"
        return None
    
    def _validate_rclick(self, args, line_num):
        if args:
            try:
                int(args[0])
            except ValueError:
                return f"第 {line_num} 行: rclick 命令的点击次数必须是整数"
        return None
    
    def _validate_mpress(self, args, line_num):
        if len(args) < 1:
            return f"第 {line_num} 行: mpress 命令至少需要一个按键参数"
        
        try:
            int(args[0])
        except ValueError:
            return f"第 {line_num} 行: mpress 命令的按键参数必须是整数"
        
        if len(args) > 1:
            try:
                int(args[1])
            except ValueError:
                return f"第 {line_num} 行: mpress 命令的持续时间必须是整数"
        
        return None
    
    def _validate_wait(self, args, line_num):
        if len(args) < 1:
            return f"第 {line_num} 行: wait 命令需要一个持续时间参数"
        
        try:
            int(args[0])
        except ValueError:
            return f"第 {line_num} 行: wait 命令的持续时间必须是整数"
        
        return None
    
    def _handle_press(self, args):
        key = args[0]
        duration = int(args[1]) if len(args) > 1 else 50
        self.scp.press(key, duration)
    
    def _handle_type(self, args):
        text = args[0]
        self.scp.type(text)
    
    def _handle_move(self, args):
        x = int(args[0])
        y = int(args[1])
        self.scp.move(x, y)
    
    def _handle_lclick(self, args):
        num = int(args[0]) if args else 1
        self.scp.lclick(num)
    
    def _handle_rclick(self, args):
        num = int(args[0]) if args else 1
        self.scp.rclick(num)
    
    def _handle_mpress(self, args):
        key = int(args[0])
        duration = int(args[1]) if len(args) > 1 else 50
        self.scp.mpress(key, duration)
    
    def _handle_wait(self, args):
        duration = int(args[0])
        self.scp.wait(duration)
    
    def validate_script(self, filepath):
        """验证脚本文件中的所有命令是否合法"""
        if not os.path.exists(filepath):
            return [f"脚本文件不存在: {filepath}"]
        
        errors = []
        
        try:
            with open(filepath, 'r', encoding='utf-8') as file:
                for line_num, line in enumerate(file, 1):
                    line = line.strip()
                    
                    # 跳过空行和注释行
                    if not line or line.startswith('#'):
                        continue
                    
                    # 解析命令
                    parts = [part.strip() for part in line.split(',')]
                    cmd = parts[0].lower()
                    args = parts[1:] if len(parts) > 1 else []
                    
                    # 验证命令
                    if cmd not in self.commands:
                        errors.append(f"第 {line_num} 行: 未知命令 '{cmd}'")
                        continue
                    
                    # 根据命令类型验证参数
                    validator_name = f"_validate_{cmd}"
                    if hasattr(self, validator_name):
                        validator = getattr(self, validator_name)
                        error = validator(args, line_num)
                        if error:
                            errors.append(error)
        
        except Exception as e:
            errors.append(f"读取脚本文件出错: {str(e)}")
        
        return errors
    
    def read_script(self, filepath):
        """读取并执行脚本文件"""
        # 先验证脚本
        errors = self.validate_script(filepath)
        if errors:
            logging.error("脚本验证失败，存在以下错误:")
            for error in errors:
                logging.error(error)
            return False
        
        logging.info(f"脚本验证通过，开始执行: {filepath}")
        
        try:
            with open(filepath, 'r', encoding='utf-8') as file:
                for line_num, line in enumerate(file, 1):
                    line = line.strip()
                    
                    # 跳过空行和注释行
                    if not line or line.startswith('#'):
                        continue
                    
                    try:
                        # 解析命令
                        parts = [part.strip() for part in line.split(',')]
                        cmd = parts[0].lower()
                        args = parts[1:] if len(parts) > 1 else []
                        
                        # 执行命令
                        self.commands[cmd](args)
                    
                    except Exception as e:
                        logging.error(f"执行命令出错 (行 {line_num}): {line}")
                        logging.error(f"错误信息: {str(e)}")
                        return False
            
            logging.info(f"脚本执行完成: {filepath}")
            return True
        
        except Exception as e:
            logging.error(f"读取脚本文件出错: {str(e)}")
            return False


def main():
    if len(sys.argv) < 2:
        print("用法: python reader.py <脚本文件路径>")
        return
    
    script_path = sys.argv[1]
    reader = ScriptReader()
    reader.read_script(script_path)


if __name__ == "__main__":
    main()