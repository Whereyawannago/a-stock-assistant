// Day 9: 封装与访问控制
// 任务：理解 private/public/protected 和 getter/setter

public class Day09_Encapsulation {
    public static void main(String[] args) {
        
        // ===== 任务 1: 使用封装的类 =====
        System.out.println("=== 封装的 Person 类 ===");
        
        Person person1 = new Person("张三", 25);
        person1.display();
        
        // 尝试直接访问私有属性（会报错）
        // person1.name = "李四";  // ❌ 编译错误
        // person1.age = -5;       // ❌ 编译错误
        
        // 使用公共方法访问
        person1.setName("李四");
        person1.setAge(26);
        person1.display();
        
        
        // ===== 任务 2: 验证 setter 的数据验证 =====
        System.out.println("\n=== 数据验证测试 ===");
        
        Person person2 = new Person("王五", 30);
        
        // 尝试设置非法年龄
        person2.setAge(-5);   // 应该被拒绝
        person2.setAge(150);  // 应该被拒绝
        person2.setAge(35);   // 合法
        
        person2.display();
        
        
        // ===== 任务 3: 银行账户类 =====
        System.out.println("\n=== 银行账户类 ===");
        
        BankAccount account1 = new BankAccount("123456789", "张三", 1000.0);
        account1.display();
        
        account1.deposit(500.0);
        account1.withdraw(200.0);
        account1.withdraw(2000.0);  // 余额不足
        
        account1.display();
        
        
        // ===== 任务 4: 不同访问修饰符测试 =====
        System.out.println("\n=== 访问修饰符测试 ===");
        
        AccessTest test = new AccessTest();
        test.publicVar = 100;
        // test.privateVar = 200;  // ❌ 编译错误
        // test.protectedVar = 300; // ❌ 编译错误（不同包）
        
        test.setPrivateVar(200);
        System.out.println("publicVar: " + test.publicVar);
        System.out.println("privateVar: " + test.getPrivateVar());
    }
}

// ===== Person 类（封装示例）=====
class Person {
    // 私有属性
    private String name;
    private int age;
    
    // 构造方法
    public Person(String name, int age) {
        setName(name);
        setAge(age);
    }
    
    // Getter 方法
    public String getName() {
        return name;
    }
    
    public int getAge() {
        return age;
    }
    
    // Setter 方法（带数据验证）
    public void setName(String name) {
        if (name != null && !name.isEmpty()) {
            this.name = name;
        } else {
            System.out.println("姓名不能为空！");
        }
    }
    
    public void setAge(int age) {
        if (age >= 0 && age <= 120) {
            this.age = age;
        } else {
            System.out.println("年龄必须在 0-120 之间！设置失败");
        }
    }
    
    // 显示信息
    public void display() {
        System.out.println("姓名：" + name + "，年龄：" + age);
    }
}

// ===== BankAccount 类（银行账户）=====
class BankAccount {
    private String accountNumber;
    private String owner;
    private double balance;
    
    public BankAccount(String accountNumber, String owner, double balance) {
        this.accountNumber = accountNumber;
        this.owner = owner;
        this.balance = balance;
    }
    
    // 存款
    public void deposit(double amount) {
        if (amount > 0) {
            balance += amount;
            System.out.println("✓ 存入：" + amount + " 元，当前余额：" + balance);
        } else {
            System.out.println("✗ 存款金额必须大于 0");
        }
    }
    
    // 取款
    public void withdraw(double amount) {
        if (amount > 0 && amount <= balance) {
            balance -= amount;
            System.out.println("✓ 取出：" + amount + " 元，当前余额：" + balance);
        } else if (amount > balance) {
            System.out.println("✗ 余额不足！当前余额：" + balance);
        } else {
            System.out.println("✗ 取款金额必须大于 0");
        }
    }
    
    // 显示账户信息
    public void display() {
        System.out.println("账户：" + accountNumber + "，户名：" + owner + "，余额：" + balance + " 元");
    }
    
    // Getter
    public double getBalance() {
        return balance;
    }
}

// ===== 访问修饰符测试类 =====
class AccessTest {
    public int publicVar = 0;
    private int privateVar = 0;
    protected int protectedVar = 0;
    int defaultVar = 0;  // 默认（包级私有）
    
    public void setPrivateVar(int value) {
        privateVar = value;
    }
    
    public int getPrivateVar() {
        return privateVar;
    }
}
