# Java 两周快速入门 - 练习代码模板 📚

这是为你的 Java 学习计划配套的练习代码模板，共 14 个文件，对应 14 天的学习内容。

---

## 📁 文件列表

### 第一周：基础语法

| 文件 | 主题 | 关键知识点 |
|------|------|------------|
| `Day01-HelloWorld.java` | 环境搭建 | 第一个 Java 程序 |
| `Day02-Variables.java` | 变量与数据类型 | 8 种基本类型、类型转换 |
| `Day03-Calculator.java` | 运算符 | 算术、关系、逻辑运算 |
| `Day04-Conditionals.java` | 条件语句 | if-else、switch-case |
| `Day05-Loops.java` | 循环 | for、while、do-while |
| `Day06-Arrays.java` | 数组 | 一维/二维数组、排序 |
| `Day07-Review-Project.java` | 复习项目 | 学生成绩管理系统 |

### 第二周：面向对象

| 文件 | 主题 | 关键知识点 |
|------|------|------------|
| `Day08-ClassObject.java` | 类与对象 | 类定义、构造方法 |
| `Day09-Encapsulation.java` | 封装 | private/public、getter/setter |
| `Day10-Inheritance.java` | 继承 | extends、方法重写、super |
| `Day11-Polymorphism.java` | 多态 | 抽象类、向上/向下转型 |
| `Day12-Interface.java` | 接口 | implements、默认方法 |
| `Day13-Exception.java` | 异常处理 | try-catch、自定义异常 |
| `Day14-Final-Project.java` | 综合项目 | 图书管理系统 |

---

## 🚀 如何使用

### 1. 编译单个文件

```bash
cd /root/.openclaw/workspace/java-practice

# 编译
javac Day01-HelloWorld.java

# 运行
java Day01-HelloWorld
```

### 2. 在 IntelliJ IDEA 中打开

1. 打开 IntelliJ IDEA
2. File → Open → 选择 `java-practice` 文件夹
3. 右键任意 `.java` 文件 → Run

### 3. 学习建议

1. **不要直接看答案**：先自己尝试完成 `🎯 挑战任务`
2. **修改代码实验**：改变参数，观察输出变化
3. **添加新功能**：在现有代码基础上扩展
4. **记录问题**：遇到错误先查再问

---

## 📝 每日学习流程

```
1. 阅读当天对应的代码文件（5 分钟）
2. 理解每段代码的作用（10 分钟）
3. 亲手敲一遍代码（30-60 分钟）
4. 完成挑战任务（30-60 分钟）
5. 尝试修改/扩展代码（30 分钟）
6. 记录学习笔记（10 分钟）
```

---

## 🔧 常见问题

### Q: 编译报错 "找不到符号"
A: 检查类名是否与文件名一致（区分大小写）

### Q: 运行报错 "主方法不存在"
A: 确保类中有 `public static void main(String[] args)` 方法

### Q: 中文显示乱码
A: 编译时添加编码参数：`javac -encoding UTF-8 xxx.java`

---

## 📚 配套资源

- 学习计划文档：[Java 两周快速入门学习计划](https://feishu.cn/docx/CHBPdy8SQoU8HPx8djYclhbwn9c)
- 菜鸟教程：https://www.runoob.com/java/java-tutorial.html
- 廖雪峰 Java：https://www.liaoxuefeng.com/wiki/1252599548343744

---

## 💡 学习提示

> ⭐ **代码是敲出来的，不是看出来的！**
> 
> 看懂 100 遍不如自己动手写 1 遍。
> 
> 遇到错误不要怕，每一个错误都是学习的机会。

---

_创建时间：2026-02-28_
_适用人群：Java 零基础初学者_
_预计完成时间：14 天（每天 2-4 小时）_
