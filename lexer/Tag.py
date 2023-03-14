class Tag:
    # 终结符号词法单元对应常量(由128开始，避开ascii码范围)

    # 基本数据类型
    INTEGER = 128
    REAL = 129
    CHAR = 0
    BOOLEAN = 0
    STRING = 130
    ARRAY = 131

    OF = 132

    # 条件表达式
    TRUE = 133
    FALSE = 134
    AND = 135
    OR = 136
    NOT = 137
    EQ = 138  # equal
    GE = 139  # greater equal
    LE = 140  # less equal
    NE = 141  # not equal

    # 变量
    ID = 142

    # 关键字
    IF = 143
    THEN = 144
    ELSE = 145
    ENDIF = 146
    ARROW = 148

    FOR = 147
    TO = 149
    DO = 150
    WHILE = 151
    REPEAT = 152
    UNTIL = 153
    BREAK = 0

    MINUS = 155
    TEMP = 156

    DIV = -1
    MOD = -1
