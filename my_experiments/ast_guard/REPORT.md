# AST Guard + AST Chunker 学习笔记

## 1. 今天完成了什么

今天我实现了两个部分：

1. **AST Guard**：用于在代码编辑前做安全检查。
2. **AST Chunker**：用于把 Python 源码按函数 / 类切成结构化 chunk，为 W2 的 RAGFlow 二开做准备。

我完成的文件：

| 文件             | 作用                  | 当前状态             |
| ---------------- | --------------------- | -------------------- |
| `guard.py`       | 代码编辑安全检查      | 已完成 / 待完善：___ |
| `test_guard.py`  | 10 坏 + 10 好测试     | 已完成 / 待完善：___ |
| `ast_chunker.py` | Python AST 结构化切块 | 已完成 / 待完善：___ |
| `REPORT.md`      | 实验报告              | 已完成 / 待完善：___ |

---

## 2. AST Guard 的核心流程

我现在理解的检查流程是：

```text
read_file
  |
  v
获得 original_code
记录 expected_mtime
  |
  v
LLM 根据 original_code 生成 new_code / patch
  |
  v
本地安全检查
  |
  ├─ 1. 检查 new_code 是否语法合法
  |      通过 ast.parse(new_code)
  |
  ├─ 2. 检查关键函数 / 类是否消失
  |      对 original_code 和 new_code 分别 ast.parse
  |      提取函数 / 类集合并做 diff
  |
  ├─ 3. 检查 mtime 是否变化
  |      确认 read_file 和 write_file 之间没有外部修改
  |
  v
通过：write_file
拒绝：不写入，提示原因
```

用代码表达大概是：

```python
def check_edit(original_code, new_code, file_path=None, expected_mtime=None):
    # 1. mtime 校验
    # 2. syntax 校验
    # 3. structure diff
    # 4. 返回 True / False
```

我对这个流程的理解：

​	

> ___

---

## 3. 语法检查：ast.parse + compile

### 3.1 ast.parse 的作用

`ast.parse(code)` 的作用是：

​	建立抽象语法树，可以通过这个来判断语法有没有问题，以及检查前后代码是否被修改

> ___

它能发现的问题包括：

\- 括号、引号没有闭合

\- 函数定义缺少冒号
\- 缩进不合法

- ___
- ___
- ___

例如：

```python
def add(a, b):
    return (a + b
```

会被拦截，因为：

​	括号没有闭合

> ___

### 3.2 为什么还需要 compile

今天我遇到一个 case：

```python
return 123
```

一开始它没有被 `ast.parse` 拦住，原因是：

​	`return 123` 本身可以被解析成一个 `ast.Return` 节点，所以 `ast.parse` 不一定报错。但它出现在模块顶层，不在任何函数内部，属于“位置不合法”的代码，需要到编译阶段才能被发现。

> ___

后来我加了：

```python
compile(code, "<string>", "exec")
```

它能拦截：

- 顶层 `return`

  循环外的 `break`

  循环外的 `continue`

- ___

- ___

所以最终的语法检查顺序是：

```text
ast.parse -> compile
```

我对这件事的理解：

`ast.parse` 负责把代码解析成语法树，适合做结构分析，比如提取函数和类；`compile` 负责检查这段代码是否能真正作为 Python 代码被编译，能发现顶层 `return`、循环外 `break/continue` 这类上下文错误。

所以在 AST Guard 里，不能只依赖 `ast.parse`。更稳的做法是先 `ast.parse` 拿到 AST，再用 `compile` 检查这棵 AST 是否能成为合法代码。

> ___

---

## 4. 关键结构 diff

### 4.1 提取了哪些结构

我用 AST 提取了这些顶层结构：

| AST 节点               | 代表什么 |
| ---------------------- | -------- |
| `ast.FunctionDef`      | __函数_  |
| `ast.AsyncFunctionDef` | ___      |
| `ast.ClassDef`         | ___      |

当前只提取 **顶层结构**，没有提取：

- 类内部方法
- 嵌套函数
- ___

### 4.2 为什么检查“不能消失”

原始代码里有：

```python
class Agent:
    pass

def add(a, b):
    return a + b
```

如果新代码变成：

```python
def add(a, b):
    return a + b
```

那么 `Agent` 消失了。  
这类情况应该被拒绝，因为：

 	目前大模型策略就是用户的行为常常是修改某个函数方法或增加功能，

> ___

### 4.3 为什么允许新增函数 / 类

当前策略允许新增结构，例如：

```python
def helper():
    return "ok"
```

原因是：

编辑没问题可以新增

> ___

如果禁止新增，可能导致的问题是：

> ___

---

## 5. mtime 校验

mtime 的含义是：

​	上一次修改的时间

> ___

mtime 校验解决的问题是：

```text
Agent 读取文件
用户或其他进程修改文件
Agent 继续基于旧内容编辑
可能覆盖别人的修改
```

我的实现逻辑是：

```text
读取时记录 expected_mtime
编辑前读取 current_mtime
如果 current_mtime != expected_mtime，拒绝编辑
```

我对 mtime 校验的理解：

​	就是在read_file 的时候记录上一次修改时间，要编辑了，再查看一下上一次修改时间，如果不同，说明在

read_file和edit之间有其他进程对其作修改了

> ___

它不能解决的问题：

- ___
- ___

---

## 6. 测试集设计

### 6.1 坏 case

我构造了 10 个坏 case：

| case 名称                  | 类型         | 为什么应该拦截 |
| -------------------------- | ------------ | -------------- |
| `unclosed_paren`           | 语法错误     | ___            |
| `indent_error`             | 缩进错误     | ___            |
| `delete_class`             | 删除关键类   | ___            |
| `delete_function_add`      | 删除函数     | ___            |
| `delete_function_subtract` | 删除函数     | ___            |
| `missing_colon`            | 语法错误     | ___            |
| `broken_import`            | import 破坏  | ___            |
| `delete_all_functions`     | 删除全部函数 | ___            |
| `delete_all_structures`    | 删除全部结构 | ___            |
| `top_level_return`         | 编译期非法   | ___            |

### 6.2 好 case

我构造了 10 个好 case：

| case 名称                  | 类型           | 为什么应该通过 |
| -------------------------- | -------------- | -------------- |
| `change_function_body`     | 修改函数体     | ___            |
| `add_helper_function`      | 新增辅助函数   | ___            |
| `add_class_method`         | 新增类方法     | ___            |
| `add_import`               | 新增 import    | ___            |
| `change_class_method_body` | 修改类方法     | ___            |
| `add_docstring`            | 新增文档字符串 | ___            |
| `add_type_hints`           | 新增类型标注   | ___            |
| `add_try_except`           | 新增异常处理   | ___            |
| `add_constant`             | 新增常量       | ___            |
| `add_main_entry`           | 新增 main 入口 | ___            |

---

## 7. 实验结果

运行命令：

```powershell
python test_guard.py
```

输出摘要：

```text
bad blocked: ___ / 10
good accepted: ___ / 10
bad block rate: ___ %
good false kill rate: ___ %
```

当前结果说明：

> ___

如果面试官问“你的 100% 是怎么来的”，我应该回答：

> ___

---

## 8. AST Chunker

### 8.1 它解决什么问题

AST Chunker 的目标是：

​	将一段代码能够按照语义来分块，基本上就是按照代码的结构，通过ast.parse(code)来获取代码结构，然后把他变成dict字典，来变成易于存储的格式

> ___

它和普通按长度切块的区别是：

普通按长度切块会导致代码被分割，同一个方法被切断

> ___

普通切块可能把一个函数切断，导致：

> ___

AST Chunker 可以保持函数 / 类完整，优势是：

​	可以保留函数结构

> ___

### 8.2 当前 chunk metadata

每个 chunk 包含：

| 字段          | 含义 |
| ------------- | ---- |
| `file_path`   | ___  |
| `symbol_name` | ___  |
| `symbol_type` | ___  |
| `start_line`  | ___  |
| `end_line`    | ___  |
| `content`     | ___  |

### 8.3 RAG document 格式

我设计了 `to_document()`，输出格式：

```python
{
    "content": "...",
    "metadata": {
        "file_path": "...",
        "symbol_name": "...",
        "symbol_type": "...",
        "start_line": 1,
        "end_line": 10
    }
}
```

这个格式后续可以用于：

- RAGFlow chunker 插件
- 向量数据库 metadata
- 检索结果引用定位
- ___

我对 AST Chunker 和 W2 RAGFlow 的关系理解是：

​	RAGFLOW是需要向量知识库的而AST Chunker可以做到将代码段按结构划分成块来保存

> ___

---

## 9. 今天踩过 / 发现的坑

### 9.1 ast.parse 不够完整

现象：

​	会导致有些问题无法排查，比如在方法外部的return

> ___

解决：

​	加入compile编译来解决问题

> ___

### 9.2 risk_cases 目录里文件放错

我注意到 VS Code 里有：

```text
risk_cases/test_guard.py
risk_cases/guard.py
```

这可能是误放的。  
更合理的目录结构应该是：

```text
ast_guard/
├── guard.py
├── ast_chunker.py
├── test_guard.py
├── risk_cases/
│   ├── case_01_unclosed_paren.json
│   └── ...
└── REPORT.md
```

我的处理计划：

> ___

---

## 10. 局限性

当前实现的局限性：

1. 只检查顶层函数 / 类，没有检查类方法是否消失。
2. 没有检查函数签名变化。
3. 只支持 Python。
4. mtime 只能判断文件是否变化，不能判断语义冲突。
5. AST Chunker 没有处理超长 class 内部继续切分。
6. ___
7. ___

后续可以优化：

- 支持类方法级别 diff
- 支持函数签名 diff
- 支持 JS / TS AST chunker
- 将 AST Chunker 接入 RAGFlow
- ___

---

## 11. 面试表达草稿

### 30 秒版本

> 我实现了一个 AST 编辑安全检查器，用于 Coding Agent 编辑前的 read-before-edit 防护。它会先做 mtime 校验，再用 `ast.parse + compile` 检查语法和编译合法性，最后通过 AST diff 确保原有顶层函数和类没有凭空消失。在 10 个坏 patch 和 10 个好 patch 测试中，坏 patch 拦截率 ___%，好 patch 误杀率 ___%。同时我实现了 Python AST Chunker，为后续 RAGFlow 代码结构化切块提供 metadata。

### 2 分钟版本

> ___

### 面试官可能追问

#### Q1：为什么 `ast.parse` 后还要 `compile`？

我的回答：

​	因为ast.parse在处理无语法错误但是无法正常编译的情况无法解决

> ___

#### Q2：为什么只检查函数 / 类是否消失，而不检查所有 AST 节点变化？

我的回答：

> ___

#### Q3：mtime 校验有什么意义？

我的回答：

​	可以确保在读文件和编辑文件的时候文件是一致的没有被其他进程修改

> ___

#### Q4：AST Chunker 相比普通 chunker 有什么优势？

我的回答：

​	可以根据代码结构存储，不会切割开代码结构

> ___

---

## 12. 明天 / 后续任务

- [ ] 整理 `REPORT.md`
- [ ] 清理 `risk_cases/` 目录中误放的文件
- [ ] 把 10 坏 + 10 好 case 挪成 JSON 文件
- [ ] 准备 W1 总结文档
- [ ] Day 4 开始 RAGFlow 跑通
```

建议你填的时候别追求文采，先用自己的话写。  
尤其是这些空一定要补：

```text
为什么 compile 有必要
为什么允许新增函数
为什么 AST Chunker 比普通切块适合代码 RAG
如果面试官问 100% 拦截率怎么来的，你怎么答
```

这几个就是后面面试最可能被问到的点。