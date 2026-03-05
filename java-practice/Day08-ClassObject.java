// Day 8: 类与对象
// 任务：理解类的定义和对象的创建

public class Day08_ClassObject {
    public static void main(String[] args) {
        
        // ===== 任务 1: 创建简单的类 =====
        System.out.println("=== 创建 Student 对象 ===");
        
        Student student1 = new Student();
        student1.name = "张三";
        student1.age = 20;
        student1.major = "计算机科学";
        
        student1.introduce();
        student1.study();
        
        
        // ===== 任务 2: 使用构造方法 =====
        System.out.println("\n=== 使用构造方法创建对象 ===");
        
        Student student2 = new Student("李四", 21, "软件工程");
        student2.introduce();
        
        
        // ===== 任务 3: 多个对象 =====
        System.out.println("\n=== 创建多个对象 ===");
        
        Student[] students = {
            new Student("王五", 19, "数学"),
            new Student("赵六", 22, "物理"),
            new Student("钱七", 20, "化学")
        };
        
        for (Student s : students) {
            s.introduce();
        }
        
        
        // ===== 任务 4: 对象数组操作 =====
        System.out.println("\n=== 对象数组操作 ===");
        
        // 计算平均年龄
        int totalAge = 0;
        for (Student s : students) {
            totalAge += s.age;
        }
        double avgAge = (double) totalAge / students.length;
        System.out.println("学生平均年龄：" + avgAge);
        
        
        // ===== 🎯 挑战任务：创建 Book 类 =====
        System.out.println("\n=== 挑战任务：Book 类 ===");
        
        Book book1 = new Book("Java 编程思想", "Bruce Eckel", 89.00);
        Book book2 = new Book("Effective Java", "Joshua Bloch", 65.00);
        Book book3 = new Book("深入理解 JVM", "周志明", 79.00);
        
        book1.display();
        book2.display();
        book3.display();
        
        // 计算总价格
        double totalPrice = book1.price + book2.price + book3.price;
        System.out.println("\n三本书总价：" + totalPrice + " 元");
    }
}

// ===== Student 类定义 =====
class Student {
    // 成员变量（属性）
    String name;
    int age;
    String major;
    
    // 无参构造方法
    public Student() {
    }
    
    // 有参构造方法
    public Student(String name, int age, String major) {
        this.name = name;
        this.age = age;
        this.major = major;
    }
    
    // 成员方法（行为）
    public void introduce() {
        System.out.println("大家好，我是" + name + "，今年" + age + "岁，专业是" + major);
    }
    
    public void study() {
        System.out.println(name + " 正在学习 Java 编程...");
    }
}

// ===== Book 类定义（挑战任务）=====
class Book {
    String title;
    String author;
    double price;
    
    public Book(String title, String author, double price) {
        this.title = title;
        this.author = author;
        this.price = price;
    }
    
    public void display() {
        System.out.println("《" + title + "》by " + author + " - ¥" + price);
    }
}
