def is_eof(file):
    current_pos = file.tell()
    file.seek(0, 2)  # 将文件指针移动到文件末尾
    end_pos = file.tell()
    file.seek(current_pos)  # 将文件指针恢复到原来的位置
    return current_pos == end_pos

# 打开文件
file = open('/home/online_psdc/build_package/as-pseudocode/testcase/py_test/file.txt', 'r')

# 判断是否到达 EOF
print(is_eof(file))  # False

# 读取一行内容
line = file.readline()
print(line)  # Hello, World!

# 判断是否到达 EOF
print(is_eof(file))  # False

# 继续读取一行内容
line = file.readline()
print(line)  # This is a test file.

# 判断是否到达 EOF
print(is_eof(file))  # True
line = file.readline()
line = file.readline()
line = file.readline()

# 关闭文件
file.close()