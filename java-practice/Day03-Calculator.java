// Day 3: 运算符与表达式
// 任务：实现一个简单的计算器

import java.util.Scanner;

public class Day03_Calculator {
    public static void main(String[] args) {
        
        // ===== 任务 1: 基本算术运算 =====
        int a = 15;
        int b = 4;
        
        System.out.println("=== 基本算术运算 ===");
        System.out.println(a + " + " + b + " = " + (a + b));
        System.out.println(a + " - " + b + " = " + (a - b));
        System.out.println(a + " * " + b + " = " + (a * b));
        System.out.println(a + " / " + b + " = " + (a / b));  // 整数除法
        System.out.println(a + " % " + b + " = " + (a % b));  // 取余
        
        
        // ===== 任务 2: 自增自减 =====
        int x = 5;
        System.out.println("\n=== 自增自减 ===");
        System.out.println("x 初始值：" + x);
        System.out.println("++x（先增后用）：" + (++x));
        System.out.println("x--（先用后减）：" + (x--));
        System.out.println("x 最终值：" + x);
        
        
        // ===== 任务 3: 关系运算符 =====
        int score = 85;
        int passingScore = 60;
        
        System.out.println("\n=== 关系运算符 ===");
        System.out.println("分数：" + score);
        System.out.println("及格线：" + passingScore);
        System.out.println("是否及格？" + (score >= passingScore));
        System.out.println("是否优秀（>=90）？" + (score >= 90));
        
        
        // ===== 任务 4: 逻辑运算符 =====
        boolean hasTicket = true;
        boolean hasID = true;
        boolean isAdult = true;
        
        System.out.println("\n=== 逻辑运算符 ===");
        System.out.println("有票且有身份证？" + (hasTicket && hasID));
        System.out.println("有票或有身份证？" + (hasTicket || hasID));
        System.out.println("是否未成年？" + (!isAdult));
        
        
        // ===== 任务 5: 三元运算符 =====
        int time = 14;
        String greeting = (time < 12) ? "早上好" : "下午好";
        
        System.out.println("\n=== 三元运算符 ===");
        System.out.println("当前时间：" + time + "点");
        System.out.println("问候语：" + greeting);
        
        
        // ===== 🎯 挑战任务：简易计算器 =====
        // 使用 Scanner 接收用户输入，实现四则运算
        
        Scanner scanner = new Scanner(System.in);
        
        System.out.println("\n=== 挑战任务：简易计算器 ===");
        System.out.print("请输入第一个数字：");
        double num1 = scanner.nextDouble();
        
        System.out.print("请输入运算符（+ - * /）：");
        char operator = scanner.next().charAt(0);
        
        System.out.print("请输入第二个数字：");
        double num2 = scanner.nextDouble();
        
        double result = 0;
        boolean isValid = true;
        
        switch (operator) {
            case '+':
                result = num1 + num2;
                break;
            case '-':
                result = num1 - num2;
                break;
            case '*':
                result = num1 * num2;
                break;
            case '/':
                if (num2 != 0) {
                    result = num1 / num2;
                } else {
                    System.out.println("错误：除数不能为 0！");
                    isValid = false;
                }
                break;
            default:
                System.out.println("错误：无效的运算符！");
                isValid = false;
        }
        
        if (isValid) {
            System.out.println("结果：" + num1 + " " + operator + " " + num2 + " = " + result);
        }
        
        scanner.close();
    }
}
