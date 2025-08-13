import os
import sys
import re
import logging
from Scripter import Scripter

logger = logging.getLogger('Reader')
logger.setLevel(logging.INFO)
if not logger.handlers:
    formatter = logging.Formatter('%(asctime)s - [%(name)s] - %(levelname)s - %(message)s')
    handler = logging.StreamHandler()
    handler.setFormatter(formatter)
    logger.addHandler(handler)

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
        self.slot_positions = []
        self.has_valid_slots = False
    
    def _validate_press(self, args, line_num):
        if len(args) < 1:
            return f"第 {line_num} 行: press 命令至少需要一个按键参数"
        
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
        if len(args) < 1:
            return f"第 {line_num} 行: move 命令至少需要一个参数"
        
        if len(args) == 1:
            try:
                slot_index = int(args[0])
                if not self.has_valid_slots:
                    return f"第 {line_num} 行: 脚本没有有效的槽位坐标，无法使用槽位索引"
                if slot_index < 1 or slot_index > len(self.slot_positions):
                    return f"第 {line_num} 行: 槽位索引 {slot_index} 超出范围 (1-{len(self.slot_positions)})"
            except ValueError:
                return f"第 {line_num} 行: move 命令的槽位索引必须是整数"
        elif len(args) >= 2:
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
        if len(args) == 1 and self.has_valid_slots:
            try:
                slot_index = int(args[0]) - 1
                if 0 <= slot_index < len(self.slot_positions):
                    x, y = self.slot_positions[slot_index]
                    logger.info(f"读取槽位{slot_index+1}的坐标: ({x}, {y})")
                    self.scp.move(x, y)
                    return
            except ValueError:
                pass
        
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
    
    def _parse_slot_positions(self, line):
        pattern = r'\((\d+),\s*(\d+)\)'
        matches = re.findall(pattern, line)
        
        if len(matches) != 5:
            return False
        
        try:
            self.slot_positions = [(int(x), int(y)) for x, y in matches]
            return True
        except ValueError:
            return False
    
    def _print_slot_positions(self):
        for i, pos in enumerate(self.slot_positions):
            logger.info(f"槽位{i+1}坐标: ({pos[0]}, {pos[1]})")
    
    def validate_script(self, filepath):
        if not os.path.exists(filepath):
            return [f"脚本文件不存在: {filepath}"]
        
        errors = []
        
        try:
            with open(filepath, 'r', encoding='utf-8') as file:
                lines = file.readlines()
                
                if not lines:
                    return ["脚本文件为空"]
                
                first_content_line = None
                for line in lines:
                    line = line.strip()
                    if line and not line.startswith('#'):
                        first_content_line = line
                        break
                
                if first_content_line is None:
                    return ["脚本文件只包含注释或空行"]
                
                if '(' in first_content_line and ')' in first_content_line:
                    if self._parse_slot_positions(first_content_line):
                        self.has_valid_slots = True
                        logger.info("检测到有效的槽位坐标，已启用槽位移动功能")
                        self._print_slot_positions()
                    else:
                        return ["脚本文件第一个非注释行包含无效的坐标格式，应为5个 (x, y) 坐标对"]
                
                line_num = 0
                for line in lines:
                    line_num += 1
                    line = line.strip()
                    
                    if not line or line.startswith('#'):
                        continue
                    
                    if self.has_valid_slots and line == first_content_line:
                        continue
                    
                    parts = [part.strip() for part in line.split(',')]
                    cmd = parts[0].lower()
                    args = parts[1:] if len(parts) > 1 else []
                    
                    if cmd not in self.commands:
                        errors.append(f"第 {line_num} 行: 未知命令 '{cmd}'")
                        continue
                    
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
        errors = self.validate_script(filepath)
        if errors:
            logger.error("脚本验证失败，存在以下错误:")
            for error in errors:
                logger.error(error)
            return False
        
        logger.info(f"脚本验证通过，开始执行: {filepath}")
        
        try:
            with open(filepath, 'r', encoding='utf-8') as file:
                lines = file.readlines()
                
                first_content_line = None
                for line in lines:
                    line = line.strip()
                    if line and not line.startswith('#'):
                        first_content_line = line
                        break
                
                line_num = 0
                for line in lines:
                    line_num += 1
                    line = line.strip()
                    
                    if not line or line.startswith('#'):
                        continue
                    
                    if self.has_valid_slots and line == first_content_line:
                        continue
                    
                    try:
                        parts = [part.strip() for part in line.split(',')]
                        cmd = parts[0].lower()
                        args = parts[1:] if len(parts) > 1 else []
                        
                        self.commands[cmd](args)
                    
                    except Exception as e:
                        logger.error(f"执行命令出错 (行 {line_num}): {line}")
                        logger.error(f"错误信息: {str(e)}")
                        return False
            
            logger.info(f"脚本执行完成: {filepath}")
            return True
        
        except Exception as e:
            logger.error(f"读取脚本文件出错: {str(e)}")
            return False


def main():
    if len(sys.argv) < 2:
        print("用法: python reader.py <脚本文件名>")
        return
    
    script_path = f"scripts/{sys.argv[1]}"
    reader = ScriptReader()
    reader.read_script(script_path)


if __name__ == "__main__":
    main()