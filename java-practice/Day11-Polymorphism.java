// Day 11: 多态与抽象类
// 任务：理解多态、抽象类、抽象方法

import java.util.ArrayList;

public class Day11_Polymorphism {
    public static void main(String[] args) {
        
        // ===== 任务 1: 多态的基本概念 =====
        System.out.println("=== 多态测试 ===");
        
        // 父类引用指向子类对象
        Animal2 animal1 = new Dog2("大黄", 3);
        Animal2 animal2 = new Cat2("咪咪", 2);
        Animal2 animal3 = new Bird2("鹦鹉", 1);
        
        animal1.makeSound();  // 实际调用 Dog2 的 makeSound
        animal2.makeSound();  // 实际调用 Cat2 的 makeSound
        animal3.makeSound();  // 实际调用 Bird2 的 makeSound
        
        
        // ===== 任务 2: 多态数组 =====
        System.out.println("\n=== 多态数组 ===");
        
        Animal2[] animals = {
            new Dog2("小狗", 2),
            new Cat2("小猫", 1),
            new Bird2("小鸟", 3),
            new Dog2("大黄", 5)
        };
        
        for (Animal2 animal : animals) {
            animal.makeSound();
        }
        
        
        // ===== 任务 3: 向上转型与向下转型 =====
        System.out.println("\n=== 类型转换 ===");
        
        Animal2 animal4 = new Dog2("黑黑", 4);  // 向上转型（自动）
        animal4.makeSound();
        
        // 向下转型（需要强制转换）
        if (animal4 instanceof Dog2) {
            Dog2 dog = (Dog2) animal4;
            dog.guardHouse();  // 调用子类特有方法
        }
        
        if (animal4 instanceof Cat2) {
            Cat2 cat = (Cat2) animal4;
            cat.catchMouse();
        } else {
            System.out.println("animal4 不是 Cat2 类型");
        }
        
        
        // ===== 任务 4: 抽象类 =====
        System.out.println("\n=== 抽象类测试 ===");
        
        // Shape2 是抽象类，不能直接实例化
        // Shape2 shape = new Shape2();  // ❌ 编译错误
        
        Shape2 circle = new Circle2(5.0);
        Shape2 rectangle = new Rectangle2(4.0, 6.0);
        Shape2 triangle = new Triangle2(3.0, 4.0, 5.0);
        
        System.out.println("圆形面积：" + String.format("%.2f", circle.calculateArea()));
        System.out.println("矩形面积：" + String.format("%.2f", rectangle.calculateArea()));
        System.out.println("三角形面积：" + String.format("%.2f", triangle.calculateArea()));
        
        
        // ===== 任务 5: 抽象类的多态 =====
        System.out.println("\n=== 抽象类多态 ===");
        
        Shape2[] shapes = {
            new Circle2(3.0),
            new Rectangle2(5.0, 4.0),
            new Triangle2(6.0, 8.0, 10.0)
        };
        
        double totalArea = 0;
        for (Shape2 shape : shapes) {
            System.out.println(shape.getName() + " 面积：" + 
                             String.format("%.2f", shape.calculateArea()));
            totalArea += shape.calculateArea();
        }
        System.out.println("总面积：" + String.format("%.2f", totalArea));
        
        
        // ===== 🎯 挑战任务：支付系统 =====
        System.out.println("\n=== 挑战任务：支付系统 ===");
        
        Payment alipay = new Alipay("张三", 100.0);
        Payment wechatPay = new WechatPay("李四", 200.0);
        Payment creditCard = new CreditCard("王五", 500.0);
        
        alipay.pay(50.0);
        wechatPay.pay(100.0);
        creditCard.pay(200.0);
        
        alipay.pay(100.0);  // 余额不足
    }
}

// ===== 抽象类：Animal2 =====
abstract class Animal2 {
    protected String name;
    protected int age;
    
    public Animal2(String name, int age) {
        this.name = name;
        this.age = age;
    }
    
    // 抽象方法（没有方法体）
    public abstract void makeSound();
    
    // 普通方法
    public void sleep() {
        System.out.println(name + " 正在睡觉");
    }
    
    public void display() {
        System.out.println("名字：" + name + "，年龄：" + age);
    }
}

// ===== 具体类：Dog2 =====
class Dog2 extends Animal2 {
    public Dog2(String name, int age) {
        super(name, age);
    }
    
    @Override
    public void makeSound() {
        System.out.println(name + " 汪汪叫！");
    }
    
    public void guardHouse() {
        System.out.println(name + " 正在看家护院");
    }
}

// ===== 具体类：Cat2 =====
class Cat2 extends Animal2 {
    public Cat2(String name, int age) {
        super(name, age);
    }
    
    @Override
    public void makeSound() {
        System.out.println(name + " 喵喵叫！");
    }
    
    public void catchMouse() {
        System.out.println(name + " 正在抓老鼠");
    }
}

// ===== 具体类：Bird2 =====
class Bird2 extends Animal2 {
    public Bird2(String name, int age) {
        super(name, age);
    }
    
    @Override
    public void makeSound() {
        System.out.println(name + " 叽叽喳喳！");
    }
    
    public void fly() {
        System.out.println(name + " 正在飞翔");
    }
}

// ===== 抽象类：Shape2 =====
abstract class Shape2 {
    protected String name;
    
    public Shape2(String name) {
        this.name = name;
    }
    
    public String getName() {
        return name;
    }
    
    // 抽象方法
    public abstract double calculateArea();
    
    // 普通方法
    public void display() {
        System.out.println("这是一个" + name);
    }
}

// ===== 具体类：Circle2 =====
class Circle2 extends Shape2 {
    private double radius;
    
    public Circle2(double radius) {
        super("圆形");
        this.radius = radius;
    }
    
    @Override
    public double calculateArea() {
        return Math.PI * radius * radius;
    }
}

// ===== 具体类：Rectangle2 =====
class Rectangle2 extends Shape2 {
    private double width;
    private double height;
    
    public Rectangle2(double width, double height) {
        super("矩形");
        this.width = width;
        this.height = height;
    }
    
    @Override
    public double calculateArea() {
        return width * height;
    }
}

// ===== 具体类：Triangle2 =====
class Triangle2 extends Shape2 {
    private double a, b, c;
    
    public Triangle2(double a, double b, double c) {
        super("三角形");
        this.a = a;
        this.b = b;
        this.c = c;
    }
    
    @Override
    public double calculateArea() {
        // 海伦公式
        double s = (a + b + c) / 2;
        return Math.sqrt(s * (s - a) * (s - b) * (s - c));
    }
}

// ===== 抽象类：Payment =====
abstract class Payment {
    protected String owner;
    protected double balance;
    
    public Payment(String owner, double balance) {
        this.owner = owner;
        this.balance = balance;
    }
    
    // 抽象方法
    public abstract void pay(double amount);
    
    // 普通方法
    public void showBalance() {
        System.out.println(owner + " 的余额：" + balance + " 元");
    }
}

// ===== 具体类：Alipay =====
class Alipay extends Payment {
    public Alipay(String owner, double balance) {
        super(owner, balance);
    }
    
    @Override
    public void pay(double amount) {
        System.out.print("支付宝支付：");
        if (amount <= balance) {
            balance -= amount;
            System.out.println("支付成功 " + amount + " 元，剩余 " + balance + " 元");
        } else {
            System.out.println("余额不足！");
        }
    }
}

// ===== 具体类：WechatPay =====
class WechatPay extends Payment {
    public WechatPay(String owner, double balance) {
        super(owner, balance);
    }
    
    @Override
    public void pay(double amount) {
        System.out.print("微信支付：");
        if (amount <= balance) {
            balance -= amount;
            System.out.println("支付成功 " + amount + " 元，剩余 " + balance + " 元");
        } else {
            System.out.println("余额不足！");
        }
    }
}

// ===== 具体类：CreditCard =====
class CreditCard extends Payment {
    private double creditLimit;
    
    public CreditCard(String owner, double balance) {
        super(owner, balance);
        this.creditLimit = 10000.0;
    }
    
    @Override
    public void pay(double amount) {
        System.out.print("信用卡支付：");
        if (amount <= balance + creditLimit) {
            balance -= amount;
            System.out.println("支付成功 " + amount + " 元，剩余 " + balance + " 元");
        } else {
            System.out.println("超出信用额度！");
        }
    }
}
