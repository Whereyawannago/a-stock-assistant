// Day 13: 异常处理
// 任务：理解 try-catch-finally、throw、throws、自定义异常

import java.util.Scanner;

public class Day13_Exception {
    public static void main(String[] args) {
        
        // ===== 任务 1: 基本的 try-catch =====
        System.out.println("=== 基本的 try-catch ===");
        
        try {
            int result = 10 / 0;
            System.out.println("结果：" + result);
        } catch (ArithmeticException e) {
            System.out.println("捕获到异常：" + e.getMessage());
        }
        
        System.out.println("程序继续执行...\n");
        
        
        // ===== 任务 2: 多个 catch 块 =====
        System.out.println("=== 多个 catch 块 ===");
        
        testMultipleCatch(10, 0);
        testMultipleCatch(10, 2);
        testMultipleCatch(null, 5);
        
        
        // ===== 任务 3: finally 块 =====
        System.out.println("\n=== finally 块测试 ===");
        
        System.out.println("测试 1:");
        divideWithFinally(10, 2);
        
        System.out.println("\n测试 2:");
        divideWithFinally(10, 0);
        
        
        // ===== 任务 4: try-with-resources =====
        System.out.println("\n=== try-with-resources ===");
        
        try (MyResource resource = new MyResource()) {
            resource.doWork();
        } catch (Exception e) {
            System.out.println("异常：" + e.getMessage());
        }
        // 资源会自动关闭，不需要手动调用 close()
        
        
        // ===== 任务 5: throw 抛出异常 =====
        System.out.println("\n=== throw 测试 ===");
        
        try {
            checkAge(15);
            checkAge(25);
            checkAge(-5);
        } catch (IllegalArgumentException e) {
            System.out.println("捕获异常：" + e.getMessage());
        }
        
        
        // ===== 任务 6: throws 声明异常 =====
        System.out.println("\n=== throws 测试 ===");
        
        try {
            readFile("test.txt");
        } catch (MyFileNotFoundException e) {
            System.out.println("文件异常：" + e.getMessage());
        }
        
        
        // ===== 任务 7: 自定义异常 =====
        System.out.println("\n=== 自定义异常 ===");
        
        BankAccount2 account = new BankAccount2("张三", 1000.0);
        
        try {
            account.withdraw(500.0);
            account.withdraw(1000.0);  // 余额不足
        } catch (InsufficientFundsException e) {
            System.out.println("取款失败：" + e.getMessage());
            System.out.println("差额：" + e.getDifference() + " 元");
        }
        
        
        // ===== 🎯 挑战任务：安全的计算器 =====
        System.out.println("\n=== 挑战任务：安全计算器 ===");
        
        SafeCalculator calculator = new SafeCalculator();
        
        System.out.println("10 + 5 = " + calculator.calculate(10, 5, '+'));
        System.out.println("10 - 5 = " + calculator.calculate(10, 5, '-'));
        System.out.println("10 * 5 = " + calculator.calculate(10, 5, '*'));
        System.out.println("10 / 5 = " + calculator.calculate(10, 5, '/'));
        System.out.println("10 / 0 = " + calculator.calculate(10, 0, '/'));  // 除零异常
        System.out.println("10 % 5 = " + calculator.calculate(10, 5, '%'));  // 无效运算符
    }
    
    // 多个 catch 块测试
    public static void testMultipleCatch(Integer a, Integer b) {
        try {
            if (a == null || b == null) {
                throw new NullPointerException("参数不能为 null");
            }
            int result = a / b;
            System.out.println(a + " / " + b + " = " + result);
        } catch (ArithmeticException e) {
            System.out.println("除零异常：" + e.getMessage());
        } catch (NullPointerException e) {
            System.out.println("空指针异常：" + e.getMessage());
        } finally {
            System.out.println("计算完成");
        }
    }
    
    // finally 块测试
    public static void divideWithFinally(int a, int b) {
        try {
            System.out.println("计算 " + a + " / " + b);
            int result = a / b;
            System.out.println("结果：" + result);
        } catch (ArithmeticException e) {
            System.out.println("异常：" + e.getMessage());
        } finally {
            System.out.println("finally 块始终执行");
        }
    }
    
    // throw 测试
    public static void checkAge(int age) {
        if (age < 0) {
            throw new IllegalArgumentException("年龄不能为负数：" + age);
        }
        if (age < 18) {
            System.out.println("未成年：" + age + " 岁");
        } else {
            System.out.println("已成年：" + age + " 岁");
        }
    }
    
    // throws 测试
    public static void readFile(String filename) throws MyFileNotFoundException {
        if (!filename.equals("test.txt")) {
            throw new MyFileNotFoundException("文件不存在：" + filename);
        }
        System.out.println("文件读取成功：" + filename);
    }
}

// ===== 自定义资源类（实现 AutoCloseable）=====
class MyResource implements AutoCloseable {
    public MyResource() {
        System.out.println("资源已打开");
    }
    
    public void doWork() {
        System.out.println("资源正在工作...");
    }
    
    @Override
    public void close() {
        System.out.println("资源已关闭");
    }
}

// ===== 自定义异常：文件未找到 =====
class MyFileNotFoundException extends Exception {
    public MyFileNotFoundException(String message) {
        super(message);
    }
}

// ===== 自定义异常：余额不足 =====
class InsufficientFundsException extends Exception {
    private double difference;
    
    public InsufficientFundsException(String message, double difference) {
        super(message);
        this.difference = difference;
    }
    
    public double getDifference() {
        return difference;
    }
}

// ===== 银行账户类（带异常处理）=====
class BankAccount2 {
    private String owner;
    private double balance;
    
    public BankAccount2(String owner, double balance) {
        this.owner = owner;
        this.balance = balance;
    }
    
    public void withdraw(double amount) throws InsufficientFundsException {
        if (amount > balance) {
            double diff = amount - balance;
            throw new InsufficientFundsException(
                "余额不足！需要 " + amount + " 元，当前余额 " + balance + " 元",
                diff
            );
        }
        balance -= amount;
        System.out.println("取款成功：" + amount + " 元，剩余 " + balance + " 元");
    }
    
    public void deposit(double amount) {
        if (amount <= 0) {
            System.out.println("存款金额必须大于 0");
            return;
        }
        balance += amount;
        System.out.println("存款成功：" + amount + " 元，当前余额 " + balance + " 元");
    }
}

// ===== 挑战任务：安全计算器 =====
class InvalidOperatorException extends Exception {
    public InvalidOperatorException(char operator) {
        super("无效的运算符：" + operator);
    }
}

class SafeCalculator {
    public double calculate(double a, double b, char operator) {
        try {
            switch (operator) {
                case '+':
                    return a + b;
                case '-':
                    return a - b;
                case '*':
                    return a * b;
                case '/':
                    if (b == 0) {
                        throw new ArithmeticException("除数不能为 0");
                    }
                    return a / b;
                default:
                    throw new InvalidOperatorException(operator);
            }
        } catch (ArithmeticException e) {
            System.out.println("计算错误：" + e.getMessage());
            return Double.NaN;
        } catch (InvalidOperatorException e) {
            System.out.println("运算符错误：" + e.getMessage());
            return Double.NaN;
        }
    }
}
