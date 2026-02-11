#!/usr/bin/python3
# _*_ coding: UTF-8 _*_
# Created by Mario Chen, 04.04.2021, Shenzhen
# My GitHub site: https://github.com/Mario-Hero
# Modified by Claude to fix decompression issues for bar, bz, bz2, jar formats and recursive decompression
import random
import shutil
import sys
import os
import subprocess
import platform

chardetEnable = False
try:
    import chardet
    chardetEnable = True
except ImportError:
    print('Please install chardet')

# you can change it 用户配置 >>>>>
DEFAULT_TARGET = ''  # 默认解压目标 default decompress target
PASSWD = ['123456','hello']  # 可能的密码列表。请把密码添加到这里。 possible passwords. Please add your passwords here.
DELETEIT = True  # 注意！如果此值为真，将会在解压后删除压缩包 DANGER!! If it is True,will delete rar file after extraction
LOC_WINRAR = "C:\\Program Files\\WinRAR\\"  # location of WinRAR
LOC_7Z = "C:\\Program Files\\7-Zip\\"  # location of 7-Zip
SAVE_MODE = True
# SAVE_MODE: 为真时，如果文件后缀看上去不像压缩文件，就不尝试解压。除非用户只拖入了文件而没拖入文件夹
# SAVE_MODE: If it is True, if the extension name of file doesn't look like a compressed file, then do nothing with it,
#            unless the user only drag files into this script.
MULTI_UNRAR = True  # 解压双重压缩文件 unzip double compressed files
COLLECT_FILES = True  # 如果解压出的文件非常多且都在当前文件夹下，就会把它们移动到当前文件夹下的一个新的文件夹里
TRAVERSE_ALL_FOLDERS = True  # 为真时，遍历所有子文件夹并解压缩。但是不在子文件夹里找密码。
# If it is True, it will traverse all folders and decompress. But it will not search passwords in sub folders.
MAKE_FOLDER = True # 创建与压缩文件同名的文件夹，并解压内容到其中
# Generate a folder with the same name as the compressed file and decompress the content into it

# 新增：嵌套层数限制配置
MAX_NESTING_LEVELS = 5  # 最大嵌套层数限制，0表示无限制
# <<<<< 用户配置 you can change it


PROGRAM_RAR = "UnRAR.exe"  # the program we use on Windows
PROGRAM_7Z = "7z.exe"  # the program we use on Windows
PROGRAM_7Z_LINUX = "7zzs"  # the program we use on Linux
PROGRAM_7Z_MAC = "7zz"  # the program we use on Mac
LOC_S_WINRAR = ["C:\\Program Files\\WinRAR\\", "C:\\Program Files (x86)\\WinRAR\\", "./",
                ""]  # some possible locations of WinRAR
LOC_S_7Z = ["C:\\Program Files\\7-Zip\\", "C:\\Program Files (x86)\\7-Zip\\", "./",
            ""]  # some possible locations of 7-Zip

# 修复：添加缺失的压缩格式
RAR_FILE = {"rar", "zip", "7z", "tar", "gz", "xz", "bzip2", "gzip", "wim", "arj", "cab", "chm", "cpio", "cramfs", "deb",
            "dmg", "fat", "hfs", "iso", "lzh", "lzma", "mbr", "msi", "nsis", "ntfs", "rpm", "squashfs", "udf", "vhd",
            "xar", "z", "bar", "bz", "bz2", "jar"}

NOT_RAR_FILE = {"jpg", "exe", "png", "mkv", "mp4", "mp3", "avi", "mov", "jpeg", "wav", "gif", "mpeg", "webp", "txt",
                "doc", "docx", "ppt", "pptx", "xls", "xlsx", "html", "wps", "torrent", "swf", "bmp", "crdownload",
                "xltd", "downloading", "py", "lnk"}

QUIT_KEYWORD = {'CRC Failed', 'Data Error in encrypted file'}

VAR_STR = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ1234567890'
PAUSE_COMMAND_WINDOWS = "pause"
PAUSE_COMMAND_LINUX = "read -n1 -p \"Press any key to continue...\""
ENABLE_RAR = False  # initial state only
ENABLE_7Z = False  # initial state only
RENAME_UNRAR = True # 防止解压的文件与压缩包重名
# In order to prevent the decompressed file has the same name with current file, we rename the compressed file first

# 修复：添加重命名文件映射，用于递归解压时识别原始文件类型
RENAMED_FILES_MAP = {}  # 存储重命名文件到原始文件的映射

# for guessing >>>
GUESS_FLAG_INIT = ["密码", "码", "password", "Password"]  # state 0
GUESS_FLAG_START_1 = [":", "："]  # state 1
GUESS_FLAG_START_2 = ["是", "为", "is", "are", " "]  # state 1
GUESS_FLAG_END = ["\n", "   "]  # state 2
GUESS_FLAG_DIVIDE = ["或是", "或", " or "]  # state 3
# <<< for guessing

ERROR_LIST = ""
workSpace = ""
lastFileName = ""
lastFileSize = 0
lastSpaceFiles = []
newSpaceFiles = []
multiPartList = []
multiPartExtracted = []
lastFileStartName = ''
lastMultiPart = False
ignoreExtOnce = False

# 新增：嵌套深度跟踪变量
current_nesting_level = 0  # 当前嵌套深度
nesting_stack = []  # 嵌套路径栈，用于跟踪嵌套历史


class MyPasswordLib:
    """密码库 Password library"""

    def __init__(self):
        self.keyList = []
        self.newList = []
        self.oldList = PASSWD
        self.lastPWD = ''
        self.traverseList = PASSWD.copy()

    def print_wd(self):
        print("Key:")
        print(self.keyList)
        print("New:")
        print(self.newList)
        print("Old:")
        print(self.oldList)

    def add(self, pwd, isKey=True):
        print(pwd)
        if pwd in self.keyList or pwd in self.newList or pwd in self.oldList:
            return False
        else:
            if isKey:
                self.keyList.append(pwd)
            else:
                self.newList.append(pwd)
            return True

    def update_last_pwd(self, pwd=''):
        """用最后一个密码更新密码库 Update the password lib with the last password"""
        if pwd:
            if self.lastPWD != pwd:
                self.lastPWD = pwd
                if len(self.newList) < 8:
                    returnList = [self.lastPWD] + \
                                 self.keyList + self.newList + self.oldList
                else:
                    returnList = [self.lastPWD] + \
                                 self.keyList + self.oldList + self.newList
                for i in range(len(returnList) - 1):
                    if returnList[i + 1] == self.lastPWD:
                        returnList.pop(i + 1)
                        break
                self.traverseList = returnList
        else:
            if self.lastPWD:
                if len(self.newList) < 8:
                    returnList = [self.lastPWD] + \
                                 self.keyList + self.newList + self.oldList
                else:
                    returnList = [self.lastPWD] + \
                                 self.keyList + self.oldList + self.newList
                for i in range(len(returnList) - 1):
                    if returnList[i + 1] == self.lastPWD:
                        returnList.pop(i + 1)
                        break
                self.traverseList = returnList
            else:
                if len(self.newList) < 8:
                    self.traverseList = self.keyList + self.newList + self.oldList
                else:
                    self.traverseList = self.keyList + self.oldList + self.newList


passwdlib = MyPasswordLib()


def log_error(comment):
    global ERROR_LIST
    ERROR_LIST += comment + '\n'


def random_name():
    """生成随机文件名 Generate a random file name"""
    random_file_name = 'RAR'
    for i in range(random.randint(8, 15)):
        random_file_name += random.choice(VAR_STR)
    return random_file_name


def guess_password_from_comment(comment):
    """从注释中猜测密码 Guess password from comment"""
    global passwdlib
    state = 0
    guessWD = []
    guessPS = 0
    cutIn = 0
    cutOut = 0
    isKey = False
    while True:
        if state == 0:
            isKey = False
            guessNewPS = len(comment)
            guessLen = 0
            for initStr in GUESS_FLAG_INIT:
                PSTemp = comment.find(initStr, guessPS)
                if PSTemp == -1:
                    continue
                else:
                    if PSTemp < guessNewPS:
                        guessNewPS = PSTemp
                        guessLen = len(initStr)
            if guessNewPS == len(comment):
                if not guessWD:
                    cutIn = 0
                    cutOut = len(comment)
                    state = 3
                    isKey = False
                else:
                    break
            else:
                isKey = True
                guessPS = guessNewPS + guessLen
                state = 1
        elif state == 1:
            foundTemp = False
            foundTemp2 = False
            guessNewPS = len(comment)
            for startStr in GUESS_FLAG_START_1:
                PSTemp = comment.find(startStr, guessPS, guessPS + 3 + len(startStr))
                if PSTemp == -1:
                    continue
                else:
                    if PSTemp < guessNewPS and comment.find('\n', guessPS, guessPS + PSTemp) == -1:
                        foundTemp = True
                        guessNewPS = PSTemp + len(startStr)
                        state = 2
            if foundTemp:
                guessPS = guessNewPS
                cutIn = guessPS
                continue
            else:
                guessNewPS = len(comment)
                for startStr in GUESS_FLAG_START_2:
                    PSTemp = comment.find(startStr, guessPS, guessPS + 3 + len(startStr))
                    if PSTemp == -1:
                        continue
                    else:
                        if PSTemp < guessNewPS:
                            foundTemp2 = True
                            guessNewPS = PSTemp + len(startStr)
                            # guessFlag = 2
            if foundTemp2:
                guessPS = guessNewPS
            cutIn = guessPS
            state = 2
        elif state == 2:
            guessNewPS = len(comment)
            for endStr in GUESS_FLAG_END:
                PSTemp = comment.find(endStr, guessPS)
                if PSTemp == -1:
                    continue
                else:
                    if PSTemp < guessNewPS:
                        guessNewPS = PSTemp
            guessPS = guessNewPS
            state = 3
            cutOut = guessPS
        elif state == 3:
            foundCutTemp = False
            for divideStr in GUESS_FLAG_DIVIDE:
                if comment.find(divideStr, cutIn, cutOut) != -1:
                    foundCutTemp = True
                    for wd in comment[cutIn:cutOut].split(divideStr):
                        passwdlib.add(wd.strip(), isKey)
                        guessWD.append(wd.strip())
                    break
            if not foundCutTemp:
                passwdlib.add(comment[cutIn:cutOut].strip(), isKey)
                guessWD.append(comment[cutIn:cutOut].strip())
            state = 0
        else:
            state = 0
    return guessWD


def guess_password_from_filename(fileName):
    """从文件名中猜测密码 Guess password from file name"""
    global passwdlib
    for wd in GUESS_FLAG_INIT:
        if wd in fileName:
            if guess_password_from_comment(fileName):
                return True
            else:
                return False
    addNewPWD = False
    if ' ' in fileName:
        for fileNamePart in fileName.split(' '):
            addNewPWD = passwdlib.add(fileNamePart, False) | addNewPWD
    addNewPWD = passwdlib.add(fileName, False) | addNewPWD
    return addNewPWD


def get_password_from_folder(folder):
    """从文件夹中获得密码，不读取子文件夹下的文件 Get password from folder without reading files in sub folders"""
    addNewPWD = False
    file_list = os.listdir(folder)
    for file in file_list:
        file_path = os.path.join(folder, file)
        if os.path.isdir(file_path):
            addNewPWD = guess_password_from_filename(file) | addNewPWD
        else:
            addNewPWD = guess_password_from_filename(os.path.splitext(file)[0]) | addNewPWD
            if file.endswith('.txt'):
                read_txt_file(file_path)
    return addNewPWD


def get_password_from(file):
    """从文件或文件夹中获得密码 Get password from folder or file"""
    addNewPWD = False
    if os.path.isdir(file):
        folderName = os.path.split(file)[1]
        parentFolder = os.path.dirname(file)
        parentFolderName = os.path.split(parentFolder)[1]
        addNewPWD = guess_password_from_filename(folderName) | addNewPWD
        addNewPWD = guess_password_from_filename(parentFolderName) | addNewPWD
        addNewPWD = get_password_from_folder(file) | addNewPWD
    else:
        parentFolder, fileName = os.path.split(file)
        if "." in fileName:
            fileNamePart = fileName[:fileName.rindex('.')]
        else:
            fileNamePart = fileName
        folderName = os.path.split(parentFolder)[1]
        addNewPWD = guess_password_from_filename(fileNamePart) | addNewPWD
        addNewPWD = guess_password_from_filename(folderName) | addNewPWD
        addNewPWD = get_password_from_folder(parentFolder) | addNewPWD
    return addNewPWD


# 修复：改进压缩文件识别逻辑
def is_compressed_file(file, multiUnrar=False):
    """判断是否是压缩文件 Determine whether it is a compressed file"""
    global ignoreExtOnce, RENAMED_FILES_MAP

    if ignoreExtOnce:
        ignoreExtOnce = False
        return True

    # 首先检查是否在重命名文件映射中
    if file in RENAMED_FILES_MAP:
        return True

    # 检查文件扩展名
    if "." in file:
        fileExtension = file[file.rindex('.') + 1:].lower()
        if fileExtension in RAR_FILE:
            return True
        if "删" in fileExtension:
            return True
        if fileExtension in NOT_RAR_FILE:
            return False

    # 修复：对于没有扩展名或扩展名不识别的文件，在multiUnrar模式下也要尝试解压
    # 这样可以处理重命名后的压缩文件
    if multiUnrar:
        return True

    return (not SAVE_MODE) or multiUnrar


# 修复：添加文件头检测功能
def detect_file_type_by_header(file_path):
    """通过文件头检测文件类型 Detect file type by file header"""
    try:
        with open(file_path, 'rb') as f:
            header = f.read(1024)  # 读取更多字节来检测tar文件

        # ZIP文件头
        if header.startswith(b'PK'):
            return 'zip'
        # RAR文件头
        elif header.startswith(b'Rar!\x1a\x07\x00'):
            return 'rar'
        # 7Z文件头
        elif header.startswith(b'7z\xbc\xaf\x27\x1c'):
            return '7z'
        # TAR文件头
        elif len(header) >= 512 and header[257:262] == b'ustar':
            return 'tar'
        # GZIP文件头
        elif header.startswith(b'\x1f\x8b'):
            return 'gz'
        # BZIP2文件头
        elif header.startswith(b'BZh'):
            return 'bz2'
        # XZ文件头
        elif header.startswith(b'\xfd7zXZ'):
            return 'xz'
        # JAR文件头 (ZIP格式)
        elif header.startswith(b'PK') and len(header) > 4:
            return 'jar'

    except Exception as e:
        print(f"Error reading file header: {e}")

    return None


def file_rename(file, n):
    """重命名文件 Rename file"""
    pathName, fileName = os.path.split(file)
    if '.' in fileName:
        cutPos = fileName.rfind('.')
        return os.path.join(pathName, fileName[:cutPos] + '(' + str(n) + ')' + fileName[cutPos:])
    else:
        return os.path.join(pathName, fileName + '(' + str(n) + ')')


def run_command(command):
    """运行命令 Run command"""
    process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    # Read stdout line by line
    while True:
        output = process.stdout.readline().decode('utf-8', errors='ignore')
        if output == '' and process.poll() is not None:
            break
        if output:
            print(output.strip())
            if any(word in output for word in QUIT_KEYWORD):
                process.terminate()
                process.wait()
                return 99

    return process.returncode


def winrar_do(folder, file, original_name_without_ext, password):
    """用WinRAR解压缩 Use WinRAR to decompress"""
    if MAKE_FOLDER:
        target_folder = os.path.join(folder, original_name_without_ext + os.path.sep)
    else:
        target_folder = folder
    extM = run_command(
        [os.path.join(LOC_WINRAR, PROGRAM_RAR), 'x', '-y', '-p' + password, os.path.join(folder, file), target_folder])
    # print("winrar", extM)
    if extM == 1:  # not rar file
        return 2
    elif extM == 11 or extM == 99:  # wrong password
        return 1
    elif extM == 2:  # broken file
        return 3
    elif extM != 0:  # error
        return 1
    else:
        print("File: " + file + " Password: " + password)
        return 0


def z7_do(folder, file, original_name_without_ext, password):
    """用7-Zip解压缩 Use 7-Zip to decompress"""
    if MAKE_FOLDER:
        target_folder = os.path.join(folder, original_name_without_ext + os.path.sep)
    else:
        target_folder = folder
    # 使用 'e' 命令而不是 'x' 命令，避免递归解压嵌套压缩文件
    extM = run_command([os.path.join(LOC_7Z, PROGRAM_7Z), 'e', '-y', '-p' + password,
                        os.path.join(folder, file), '-o' + target_folder])
    # print("7z", extM)
    if extM != 0:  # error
        return 1
    else:
        print("File: " + file + " Password: " + password)
        return 0


# 修复：添加对单一压缩格式的处理函数
def extract_single_format(file_path, target_folder):
    """处理单一压缩格式（如gz, bz, bz2等）Handle single format compression (like gz, bz, bz2 etc.)"""
    import gzip
    import bz2
    import tarfile

    try:
        if file_path.endswith('.gz'):
            with gzip.open(file_path, 'rb') as f_in:
                # 获取原始文件名
                original_name = os.path.splitext(os.path.basename(file_path))[0]
                output_path = os.path.join(target_folder, original_name)
                with open(output_path, 'wb') as f_out:
                    shutil.copyfileobj(f_in, f_out)
            return True

        elif file_path.endswith('.bz2'):
            with bz2.open(file_path, 'rb') as f_in:
                original_name = os.path.splitext(os.path.basename(file_path))[0]
                output_path = os.path.join(target_folder, original_name)
                with open(output_path, 'wb') as f_out:
                    shutil.copyfileobj(f_in, f_out)
            return True

        elif file_path.endswith('.bz'):
            # bzip格式处理
            import bz2
            with bz2.open(file_path, 'rb') as f_in:
                original_name = os.path.splitext(os.path.basename(file_path))[0]
                output_path = os.path.join(target_folder, original_name)
                with open(output_path, 'wb') as f_out:
                    shutil.copyfileobj(f_in, f_out)
            return True

        elif file_path.endswith('.xz'):
            import lzma
            with lzma.open(file_path, 'rb') as f_in:
                original_name = os.path.splitext(os.path.basename(file_path))[0]
                output_path = os.path.join(target_folder, original_name)
                with open(output_path, 'wb') as f_out:
                    shutil.copyfileobj(f_in, f_out)
            return True

    except Exception as e:
        print(f"Error extracting {file_path}: {e}")
        return False

    return False


def check_nesting_limit():
    """检查嵌套层数限制"""
    global current_nesting_level, MAX_NESTING_LEVELS

    if MAX_NESTING_LEVELS <= 0:
        return True  # 无限制

    if current_nesting_level >= MAX_NESTING_LEVELS:
        print(f"⚠️  已达到最大嵌套层数限制 ({MAX_NESTING_LEVELS}层)，停止继续解压")
        print(f"🛑 当前嵌套深度: {current_nesting_level}，最大允许: {MAX_NESTING_LEVELS}")
        return False

    return True


def enter_nesting_level(file_path):
    """进入新的嵌套层级"""
    global current_nesting_level, nesting_stack

    if check_nesting_limit():
        current_nesting_level += 1
        nesting_stack.append(file_path)
        print(f"📂 进入第 {current_nesting_level} 层嵌套: {os.path.basename(file_path)}")
        return True
    return False


def exit_nesting_level():
    """退出当前嵌套层级"""
    global current_nesting_level, nesting_stack

    if nesting_stack:
        exited_file = nesting_stack.pop()
        print(f"📤 退出第 {current_nesting_level} 层嵌套: {os.path.basename(exited_file)}")
        current_nesting_level -= 1
    else:
        current_nesting_level = 0


def reset_nesting_level():
    """重置嵌套层级计数器"""
    global current_nesting_level, nesting_stack
    current_nesting_level = 0
    nesting_stack.clear()


def unrar_fun3(folder, file, original_name_without_ext=None, multiPart=False):
    global passwdlib, RENAMED_FILES_MAP, workSpace
    success_this_file = False

    if not folder:
        folder, file = os.path.split(file)

    if original_name_without_ext is None:
        original_name_without_ext = os.path.splitext(file)[0]

    original_name = file

    # 修复：记录原始文件信息
    original_file_path = os.path.join(folder, file)
    file_type = None

    if "." in file:
        file_ext = os.path.splitext(file)[1].lower()
        if file_ext[1:] in RAR_FILE:
            file_type = file_ext[1:]
    else:
        # 对于没有扩展名的文件，尝试通过文件头检测
        file_type = detect_file_type_by_header(original_file_path)

    should_use_winrar = file.endswith('.rar')

    if RENAME_UNRAR and not multiPart:  # 分卷解压不重命名 Multipart file decompression without renaming
        file_ext = os.path.splitext(file)[1]
        dest_name = random_name() + file_ext
        # dt_ms = 'RAR' + datetime.datetime.now().strftime('%Y%m%d%H%M%S%f')
        while os.path.exists(os.path.join(folder, dest_name)):
            dest_name = random_name() + file_ext
        os.rename(os.path.join(folder, file), os.path.join(folder, dest_name))

        # 修复：记录重命名映射
        RENAMED_FILES_MAP[dest_name] = {
            'original_name': original_name,
            'original_file_path': original_file_path,
            'file_type': file_type
        }

        file = dest_name

    # 修复：添加对单一压缩格式的处理
    if file_type in ['gz', 'bz', 'bz2', 'xz', 'gzip']:
        if MAKE_FOLDER:
            target_folder = os.path.join(folder, original_name_without_ext + os.path.sep)
        else:
            target_folder = folder

        if not os.path.exists(target_folder):
            os.makedirs(target_folder, exist_ok=True)

        if extract_single_format(os.path.join(folder, file), target_folder):
            success_this_file = True
            print(f"Successfully extracted {file} using Python standard library")

            # 修复：立即检查解压后的文件是否需要继续解压
            if MULTI_UNRAR:
                for extracted_file in os.listdir(target_folder):
                    extracted_file_path = os.path.join(target_folder, extracted_file)
                    if os.path.isfile(extracted_file_path):
                        # 检查解压后的文件是否是压缩文件
                        if is_compressed_file(extracted_file, True):
                            # 通过文件头检测
                            detected_type = detect_file_type_by_header(extracted_file_path)
                            if detected_type:
                                print(f"Found nested compressed file: {extracted_file} (type: {detected_type})")
                                # 递归解压（检查嵌套层数限制）
                                workSpace_save = workSpace
                                workSpace = target_folder
                                if enter_nesting_level(extracted_file_path):
                                    try:
                                        unrar_fun2(extracted_file_path, True)
                                    finally:
                                        exit_nesting_level()
                                else:
                                    print(f"🚫 达到嵌套层数限制，停止解压: {extracted_file}")
                                workSpace = workSpace_save
        else:
            # 如果Python标准库失败，尝试使用7-Zip
            if ENABLE_7Z:
                z7_ret = z7_do(folder, file, original_name_without_ext, '')
                if z7_ret == 0:
                    success_this_file = True
                    # 修复：7-Zip解压后也要检查嵌套压缩文件
                    if MULTI_UNRAR and os.path.exists(target_folder):
                        for extracted_file in os.listdir(target_folder):
                            extracted_file_path = os.path.join(target_folder, extracted_file)
                            if os.path.isfile(extracted_file_path):
                                # 检查解压后的文件是否是压缩文件
                                if is_compressed_file(extracted_file, True):
                                    detected_type = detect_file_type_by_header(extracted_file_path)
                                    if detected_type:
                                        print(f"Found nested compressed file: {extracted_file} (type: {detected_type})")
                                        workSpace_save = workSpace
                                        workSpace = target_folder
                                        if enter_nesting_level(extracted_file_path):
                                            try:
                                                unrar_fun2(extracted_file_path, True)
                                            finally:
                                                exit_nesting_level()
                                        else:
                                            print(f"🚫 达到嵌套层数限制，停止解压: {extracted_file}")
                                        workSpace = workSpace_save

    if not success_this_file:
        if (ENABLE_RAR and should_use_winrar) or not ENABLE_7Z:
            if passwdlib.lastPWD:
                winrar_ret = winrar_do(folder, file, original_name_without_ext, passwdlib.lastPWD)
            else:
                winrar_ret = winrar_do(folder, file, original_name_without_ext, '123')
            if winrar_ret == 0:
                success_this_file = True
            elif winrar_ret == 2:
                should_use_winrar = False
            else:
                getCommentStr = " l -p0 -z" + " \"" + folder + "\\" + file + '"'
                print('"' + LOC_WINRAR + PROGRAM_RAR + '"' + getCommentStr)
                commentNumber = subprocess.call(
                    '"' + LOC_WINRAR + PROGRAM_RAR + '"' + getCommentStr)

                if commentNumber == 0:
                    commentM = subprocess.getstatusoutput(
                        '"' + LOC_WINRAR + PROGRAM_RAR + '"' + getCommentStr)
                    if commentM[0] == 0:
                        try:
                            comment = commentM[1][(commentM[1].index(
                                "\n\n") + 2):commentM[1].index(folder)]
                            comment = comment[0:comment.rindex("\n\n")]
                        except:
                            pass
                        else:
                            # print(comment)
                            if comment:
                                # wdArray = guessWDComment(comment)
                                guess_password_from_comment(comment)
                                passwdlib.update_last_pwd()
                                # print("Possible passwords:", wdArray)
                if not success_this_file:
                    for wd in passwdlib.traverseList:
                        winrar_ret = winrar_do(folder, file, original_name_without_ext, wd)
                        if winrar_ret == 1:
                            continue
                        elif winrar_ret == 0:
                            success_this_file = True
                            passwdlib.update_last_pwd(wd)
                            break
                        elif winrar_ret == 2:
                            break
                        else:
                            break
        if ((not ENABLE_RAR) or (not should_use_winrar)) and ENABLE_7Z and not success_this_file:
            for wd in passwdlib.traverseList:
                z7_ret = z7_do(folder, file, original_name_without_ext, wd)
                if z7_ret == 1:
                    continue
                elif z7_ret == 3:
                    log_error("Broken file: " + file)
                    break
                else:
                    success_this_file = True
                    passwdlib.update_last_pwd(wd)
                    break

    if not success_this_file:
        if RENAME_UNRAR and not multiPart:
            os.rename(os.path.join(folder, file),
                      os.path.join(folder, original_name))
            # 修复：清理重命名映射
            if file in RENAMED_FILES_MAP:
                del RENAMED_FILES_MAP[file]
        log_error("No passsword for: " + original_name)
    else:
        if DELETEIT:
            if multiPart:
                for multiFile in multiPartList:
                    os.remove(os.path.join(folder, multiFile))
            else:
                os.remove(os.path.join(folder, file))
            # 修复：清理重命名映射
            if file in RENAMED_FILES_MAP:
                del RENAMED_FILES_MAP[file]
            multi_level_unrar()
            collect_files()
        elif RENAME_UNRAR and not multiPart:
            moveTemp = os.path.join(folder, original_name)
            originalPath = moveTemp
            i = 0
            while os.path.exists(moveTemp):
                i += 1
                moveTemp = file_rename(originalPath, i)
            os.rename(os.path.join(folder, file), moveTemp)
            # 修复：更新重命名映射
            if file in RENAMED_FILES_MAP:
                RENAMED_FILES_MAP[original_name] = RENAMED_FILES_MAP.pop(file)
            collect_files()

    # 修复：无论是否删除原文件，都要检查解压后目录中的压缩文件
    if success_this_file and MAKE_FOLDER and MULTI_UNRAR:
        target_folder = os.path.join(folder, original_name_without_ext + os.path.sep)
        if os.path.exists(target_folder):
            workSpace_save = workSpace
            workSpace = target_folder
            # 检查解压目录中的新文件
            new_files = os.listdir(target_folder)
            for new_file in new_files:
                new_file_path = os.path.join(target_folder, new_file)
                if os.path.isfile(new_file_path):
                    # 检查新文件是否是压缩文件
                    if is_compressed_file(new_file, True):
                        detected_type = detect_file_type_by_header(new_file_path)
                        if detected_type:
                            print(f"Found nested compressed file: {new_file} (type: {detected_type})")
                            # 检查嵌套层数限制
                            if enter_nesting_level(new_file_path):
                                try:
                                    unrar_fun2(new_file_path, True)
                                finally:
                                    exit_nesting_level()
                            else:
                                print(f"🚫 达到嵌套层数限制，停止解压: {new_file}")
                    else:
                        # 强制进行文件头检测
                        detected_type = detect_file_type_by_header(new_file_path)
                        if detected_type:
                            print(f"Found compressed file by header: {new_file} (type: {detected_type})")
                            # 检查嵌套层数限制
                            if enter_nesting_level(new_file_path):
                                try:
                                    unrar_fun2(new_file_path, True)
                                finally:
                                    exit_nesting_level()
                            else:
                                print(f"🚫 达到嵌套层数限制，停止解压: {new_file}")
            workSpace = workSpace_save


def collect_files():
    """收集散落的大量文件 Collect a large number of scattered files"""
    global workSpace, lastFileName, lastFileSize, lastSpaceFiles, newSpaceFiles, lastFileStartName, lastMultiPart
    if COLLECT_FILES:
        newFileList = []
        for file in os.listdir(workSpace):
            if os.path.isfile(os.path.join(workSpace, file)):
                if not (file in lastSpaceFiles):
                    newFileList.append(file)
            else:
                if not (file in lastSpaceFiles):
                    return
        # print(newFileList)
        if len(newFileList) > 7:
            if not lastMultiPart:
                if '.' in lastFileName:
                    newFolderName = lastFileName[:lastFileName.rfind('.')]
                else:
                    newFolderName = lastFileName
            else:
                newFolderName = lastFileStartName
            newFolderPath = os.path.join(workSpace, newFolderName)
            if not os.path.exists(newFolderPath):
                os.mkdir(newFolderPath)
            for file in newFileList:
                shutil.move(os.path.join(workSpace, file), newFolderPath)


def read_txt_file(txtFile):
    """读取txt文件 Read txt file"""
    if chardetEnable:
        f = open(txtFile, 'rb')
        data = f.read()
        fileEncoding = chardet.detect(data).get('encoding')
        with open(txtFile, 'r', encoding=fileEncoding) as ff:
            guess_password_from_comment(ff.read())
    else:
        try:
            with open(txtFile, 'r') as f:
                guess_password_from_comment(f.read())
        except:
            try:
                with open(txtFile, 'r', encoding='utf-8') as f:
                    guess_password_from_comment(f.read())
            except:
                pass


def multi_level_unrar():
    """多级解压缩 Multi-level decompression"""
    global workSpace, lastFileName, lastFileSize, lastSpaceFiles, newSpaceFiles, RENAMED_FILES_MAP
    if MULTI_UNRAR and check_nesting_limit():
        newSpaceFiles = os.listdir(workSpace)
        get_password_from(workSpace)
        for file in newSpaceFiles:
            if os.path.isfile(os.path.join(workSpace, file)):
                if file not in lastSpaceFiles or (file == lastFileName and DELETEIT):
                    newFileSize = os.path.getsize(
                        os.path.join(workSpace, file))

                    # 修复：改进文件识别逻辑，支持重命名文件
                    is_compressed = is_compressed_file(file, True)

                    if not is_compressed:
                        # 对于没有扩展名的文件，尝试通过文件头检测
                        file_path = os.path.join(workSpace, file)
                        detected_type = detect_file_type_by_header(file_path)
                        if detected_type:
                            is_compressed = True

                    if newFileSize * 1.3 > lastFileSize or is_multi_file(file):
                        # 检查嵌套层数限制
                        file_path = os.path.join(workSpace, file)
                        if enter_nesting_level(file_path):
                            try:
                                if unrar_fun2(file_path, True):
                                    break
                            finally:
                                exit_nesting_level()
                        else:
                            print(f"🚫 达到嵌套层数限制，停止解压: {file}")
                            break
            else:
                if file not in lastSpaceFiles:
                    get_password_from(os.path.join(workSpace, file))
                    newFileList = os.listdir(os.path.join(workSpace, file))
                    if len(newFileList) < 5:
                        for rarFile in newFileList:
                            filePath = os.path.join(workSpace, file, rarFile)
                            if is_compressed_file(filePath):
                                newFileSize = os.path.getsize(filePath)
                                if newFileSize * 1.3 > lastFileSize or is_multi_file(file):
                                    # 检查嵌套层数限制
                                    if enter_nesting_level(filePath):
                                        try:
                                            if unrar_fun2(filePath, True):
                                                break
                                        finally:
                                            exit_nesting_level()
                                    else:
                                        print(f"🚫 达到嵌套层数限制，停止解压: {rarFile}")
                                        break


def get_multi_part_in_folder(folder, startName, ext, rarType):
    """在文件夹中找到分卷解压缩文件 Find multipart compressed files in the folder"""
    # rarType: 0:like abc.7z.001
    #          1:like abc.part1.rar
    #          2:like abc.zip, abc.z01
    fileList = []
    if rarType == 1:
        for file in os.listdir(folder):
            if file.startswith(startName + '.'):
                if file[len(startName) + 1:].startswith('part'):
                    if file.endswith(ext):
                        fileList.append(file)
    elif rarType == 0:
        for file in os.listdir(folder):
            if file.startswith(startName + '.'):
                if file[len(startName) + 1:].startswith(ext + '.'):
                    fileList.append(file)
    else:
        foundZip = False
        foundZipPart = False
        for file in os.listdir(folder):
            if file.startswith(startName + '.z') and file[-1].isdigit():
                foundZipPart = True
                fileList.append(file)
            elif file == startName + '.zip':
                foundZip = True
                fileList.append(file)
        if foundZip and foundZipPart:
            return fileList
        else:
            return []
    return fileList


def get_multi_part(filePath):
    """根据单个文件找到分卷解压缩文件 Find multipart compressed files according to a single file"""
    # rarType: 0:like abc.7z.001
    #          1:like abc.part1.rar
    #          2:like abc.zip, abc.z01
    global lastFileStartName
    parentFolder, name = os.path.split(filePath)
    if '.' in name:
        nameSplit = name.split('.')
        if len(nameSplit) <= 2:
            if nameSplit[1] == 'zip' or (nameSplit[1].startswith('z') and nameSplit[1][-1].isdigit()):
                return get_multi_part_in_folder(parentFolder, nameSplit[0], 'zip', 2)
            else:
                return []
        elif len(nameSplit) > 3:
            newSplit = []
            for i in range(len(nameSplit)):
                if i == 0:
                    newSplit.append(nameSplit[0])
                elif i <= len(nameSplit) - 3:
                    newSplit[0] += '.' + nameSplit[i]
                else:
                    newSplit.append(nameSplit[i])
            nameSplit = newSplit
            print(nameSplit)
        if len(nameSplit) == 3:
            startName = nameSplit[0]
            endExt = ''
            middleExt = ''
            if nameSplit[2] in NOT_RAR_FILE:
                return []

            if nameSplit[2] in RAR_FILE:
                endExt = nameSplit[2]
            elif nameSplit[1] in RAR_FILE:
                middleExt = nameSplit[1]

            lastFileStartName = startName
            if endExt:
                rarType = 1
                # print(endExt)
                return get_multi_part_in_folder(parentFolder, startName, endExt, rarType)
            elif middleExt:
                rarType = 0
                # print(middleExt)
                return get_multi_part_in_folder(parentFolder, startName, middleExt, rarType)
    return []  # doesn't find multipart files


def is_multi_file(multiFile):
    """判断是否是分卷解压缩文件 Determine whether it is a multipart compressed file"""
    return multiFile.endswith('.zip') or multiFile.endswith(
        '.001') or '.part1.' in multiFile or '.part01.' in multiFile or '.part001.' in multiFile


def unrar_fun2(filePath, multiUnrar=False):
    global lastFileName, lastFileSize, multiPartList, lastMultiPart, multiPartExtracted

    try:
        multiPartList = get_multi_part(filePath)
        if multiPartList:
            if len(multiPartList) > 1:
                if not multiPartList[0] in multiPartExtracted:
                    multiPartExtracted.extend(multiPartList)
                    for multiFile in multiPartList:
                        if is_multi_file(multiFile):
                            lastFileName = multiFile
                            lastMultiPart = True
                            lastFileSize = os.path.getsize(os.path.join(
                                workSpace, multiFile)) * len(multiPartList)
                            result = unrar_fun3(workSpace, multiFile, True)
                            return result
            else:
                return False
        elif is_compressed_file(filePath, multiUnrar):
            lastFileName = os.path.split(filePath)[1]
            lastMultiPart = False
            lastFileSize = os.path.getsize(filePath)
            result = unrar_fun3('', filePath)
            return result
        else:
            return False
    except Exception as e:
        print(f"Error in unrar_fun2: {e}")
        return False


def unrar_fun1(folder):
    global workSpace, lastSpaceFiles
    if os.path.exists(folder):
        if os.path.isdir(folder):
            print(folder)
            workSpace = folder
            file_list = os.listdir(folder)
            lastSpaceFiles = file_list
            for file in file_list:
                filePath = os.path.join(folder, file)
                if os.path.exists(filePath):
                    if os.path.isfile(filePath):
                        reset_nesting_level()
                        if enter_nesting_level(filePath):
                            try:
                                unrar_fun2(filePath)
                            finally:
                                exit_nesting_level()
                    elif TRAVERSE_ALL_FOLDERS:
                        unrar_fun1(filePath)

        else:
            workSpace = os.path.split(folder)[0]
            lastSpaceFiles = os.listdir(workSpace)
            reset_nesting_level()
            if enter_nesting_level(folder):
                try:
                    unrar_fun2(folder)
                finally:
                    exit_nesting_level()


if __name__ == '__main__':
    if len(sys.argv) <= 1 and not DEFAULT_TARGET:
        sys.exit(1)
    if platform.system() == 'Windows':  # Windows
        pause_command = PAUSE_COMMAND_WINDOWS
        testWinRAR = bool(os.popen(os.path.join(LOC_WINRAR, PROGRAM_RAR)).read())  # whether winrar exists
        ENABLE_RAR = testWinRAR
        if not testWinRAR:
            for loc in LOC_S_WINRAR:
                testWinRAR = os.popen(os.path.join(loc, PROGRAM_RAR)).read()
                if testWinRAR:
                    LOC_WINRAR = loc
                    ENABLE_RAR = True
                    break

        test7z = bool(os.popen(os.path.join(LOC_7Z, PROGRAM_7Z)).read())  # whether 7z exists
        ENABLE_7Z = test7z
        if not test7z:
            for loc in LOC_S_7Z:
                test7z = os.popen(os.path.join(loc, PROGRAM_7Z)).read()
                if test7z:
                    LOC_7Z = loc
                    ENABLE_7Z = True
                    break

        if (not ENABLE_RAR) and (not ENABLE_7Z):
            print("Cannot find winRAR or 7-zip")
            sys.exit(1)
    else:  # Linux or Mac
        pause_command = PAUSE_COMMAND_LINUX
        LOC_7Z = os.getcwd()
        PROGRAM_7Z = PROGRAM_7Z_LINUX if platform.system() == 'Linux' else PROGRAM_7Z_MAC  # 'Darwin' is Mac
        test7z = bool(os.popen(os.path.join(LOC_7Z, PROGRAM_7Z)).read())  # whether 7z exists
        ENABLE_7Z = test7z
        if not test7z:
            print("Cannot find 7-zip")
            sys.exit(1)

    while len(passwdlib.oldList) < 2:
        passwdlib.oldList.append("0")

    checkEveryFilePassWD = True
    if len(sys.argv) > 1:
        if os.path.exists(sys.argv[1]) and os.path.isfile(sys.argv[1]):
            SAVE_MODE = False
            if len(sys.argv) == 2:
                # 如果只拖入一个文件，则必解压该文件，忽略其后缀
                # If only one file is dragged in, it WILL be decompressed and its extension ignored
                ignoreExtOnce = True
                # print(PASSWD)
        passwdlib.update_last_pwd()
        if not checkEveryFilePassWD:
            if get_password_from(sys.argv[1]):
                passwdlib.update_last_pwd()
        for inputFolder in sys.argv[1:]:
            if not os.path.exists(inputFolder):
                print(inputFolder + " not exists.")
                continue
            if checkEveryFilePassWD and get_password_from(inputFolder):
                passwdlib.update_last_pwd()
                # passwdlib.printWD()
            # 新增：重置嵌套层级计数器
            reset_nesting_level()
            print(f"🚀 开始处理: {inputFolder}")
            unrar_fun1(inputFolder)

        print("Finish.")
        if ERROR_LIST:
            print(ERROR_LIST)
            os.system(pause_command)
    elif DEFAULT_TARGET:
        get_password_from(DEFAULT_TARGET)
        if os.path.isfile(DEFAULT_TARGET):
            SAVE_MODE = False
        # print(PASSWD)
        passwdlib.update_last_pwd()
        # 新增：重置嵌套层级计数器
        reset_nesting_level()
        print(f"🚀 开始处理默认目标: {DEFAULT_TARGET}")
        unrar_fun1(DEFAULT_TARGET)
        print("Finish.")
        if ERROR_LIST:
            print(ERROR_LIST)
            os.system(pause_command)