// Day 2: 变量与数据类型
// 任务：练习各种基本数据类型的使用

public class Day02_Variables {
    public static void main(String[] args) {
        
        // ===== 任务 1: 整数类型 =====
        int age = 25;                    // 年龄
        long population = 7_900_000_000L; // 世界人口（使用 long）
        
        System.out.println("=== 整数类型 ===");
        System.out.println("年龄：" + age);
        System.out.println("世界人口：" + population);
        
        
        // ===== 任务 2: 浮点类型 =====
        double price = 99.99;           // 商品价格
        float pi = 3.14159f;            // 圆周率（注意 f 后缀）
        
        System.out.println("\n=== 浮点类型 ===");
        System.out.println("价格：" + price);
        System.out.println("圆周率：" + pi);
        
        
        // ===== 任务 3: 字符与布尔 =====
        char grade = 'A';               // 成绩等级
        boolean isJavaFun = true;       // Java 有趣吗？
        
        System.out.println("\n=== 字符与布尔 ===");
        System.out.println("成绩等级：" + grade);
        System.out.println("Java 有趣吗？" + isJavaFun);
        
        
        // ===== 任务 4: 类型转换练习 =====
        int wholeNumber = 10;
        double decimalNumber = wholeNumber;  // 自动类型转换（int → double）
        
        double bigDecimal = 99.99;
        int smallInt = (int) bigDecimal;     // 强制类型转换（double → int）
        
        System.out.println("\n=== 类型转换 ===");
        System.out.println("整数转小数：" + decimalNumber);
        System.out.println("小数转整数：" + smallInt);  // 注意：会丢失小数部分
        
        
        // ===== 任务 5: 常量练习 =====
        final double TAX_RATE = 0.13;     // 税率（常量，不可修改）
        double amount = 100.0;
        double tax = amount * TAX_RATE;
        
        System.out.println("\n=== 常量练习 ===");
        System.out.println("金额：" + amount);
        System.out.println("税率：" + TAX_RATE);
        System.out.println("税额：" + tax);
        
        
        // ===== 🎯 挑战任务 =====
        // 1. 创建一个变量存储你的出生年份
        // 2. 计算你今年多少岁
        // 3. 输出结果
        
        int birthYear = ____;  // 填写你的出生年份
        int currentYear = 2026;
        int yourAge = currentYear - birthYear;
        System.out.println("\n=== 挑战任务 ===");
        System.out.println("我今年 " + yourAge + " 岁");
    }
}
