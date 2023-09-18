class Tag:
    # 终结符号词法单元对应常量(由128开始，避开ascii码范围)
    START =  128
    END =  129
    # 基本数据类型
    INTEGER =  130
    REAL =  131
    CHAR =  132
    BOOLEAN =  133
    STRING =  134
    ARRAY =  135
    OF =  136
    # 条件表达式
    TRUE =  137
    FALSE =  138
    AND =  139
    OR =  140
    NOT =  141
    EQ = 142  # equal 
    GE = 143  # greater equal 143
    LE = 144  # less equal 144
    NE = 145  # not equal 145
    # 变量
    DECLARE =  146
    ID =  147
    BASIC =  148
    # 关键字
    IF =  149
    THEN =  150
    ELSE =  151
    ENDIF =  152
    ARROW =  153
    FOR =  154
    TO =  155
    DO =  156
    WHILE =  157
    ENDWHILE =  158
    REPEAT =  159
    UNTIL =  160
    BREAK =  161
    MINUS =  162
    TEMP =  163

    DIV =  164
    MOD = 165

    OUTPUT = 166

    MID = 167

    FUNCTION = 168
    ENDFUNCTION = 169
    PROCEDURE = 170
    ENDPROCEDURE = 171
    RETURNS = 172
    RETURN = 173
    
    STRUCT = 174
    
    TYPE = 175
    ENDTYPE = 176
    
    CALL  = 177
    
    NEXT = 178
    
    ENDCASE = 179
    CASE = 180
    OTHERWISE = 181
    
    INPUT = 182
    
    BUILTEIN = 183
    
    POINTER = 184
    
    BYREF = 185
    BYVAL = 186
    
    STEP = 187
    
    READ = 188
    WRITE = 189
    APPEND = 190
    OPENFILE = 191
    READFILE = 192
    WRITEFILE = 193
    CLOSEFILE = 194
    