// Day 12: 接口
// 任务：理解 interface、implements、默认方法、静态方法

import java.util.ArrayList;

public class Day12_Interface {
    public static void main(String[] args) {
        
        // ===== 任务 1: 基本接口实现 =====
        System.out.println("=== 接口实现测试 ===");
        
        Flyable bird = new Bird3("麻雀");
        Flyable plane = new Airplane("波音 747");
        
        bird.fly();
        plane.fly();
        
        // 接口可以有多个实现
        Swimmable fish = new Fish("金鱼");
        Swimmable human = new Person2("张三");
        
        fish.swim();
        human.swim();
        
        
        // ===== 任务 2: 一个类实现多个接口 =====
        System.out.println("\n=== 多重接口实现 ===");
        
        Duck duck = new Duck("唐老鸭");
        duck.fly();
        duck.swim();
        duck.quack();
        
        
        // ===== 任务 3: 接口的默认方法 =====
        System.out.println("\n=== 默认方法测试 ===");
        
        Animal3 dog = new Dog3("大黄");
        dog.makeSound();
        dog.sleep();  // 默认方法
        dog.breathe();  // 默认方法
        
        
        // ===== 任务 4: 接口的静态方法 =====
        System.out.println("\n=== 静态方法测试 ===");
        
        // 静态方法通过接口名调用
        System.out.println("Flying 接口版本：" + Flyable.getVersion());
        System.out.println("Swimming 接口版本：" + Swimmable.getVersion());
        
        
        // ===== 任务 5: 接口作为参数类型 =====
        System.out.println("\n=== 接口作为参数 ===");
        
        performFlying(bird);
        performFlying(plane);
        
        performSwimming(fish);
        performSwimming(duck);
        
        
        // ===== 任务 6: Comparable 接口 =====
        System.out.println("\n=== Comparable 接口 ===");
        
        Student2[] students = {
            new Student2("张三", 85),
            new Student2("李四", 92),
            new Student2("王五", 78),
            new Student2("赵六", 95)
        };
        
        System.out.println("排序前：");
        for (Student2 s : students) {
            System.out.println(s.name + ": " + s.score);
        }
        
        java.util.Arrays.sort(students);
        
        System.out.println("\n排序后（按成绩从高到低）：");
        for (Student2 s : students) {
            System.out.println(s.name + ": " + s.score);
        }
        
        
        // ===== 🎯 挑战任务：USB 设备模拟 =====
        System.out.println("\n=== 挑战任务：USB 设备 ===");
        
        USBDevice mouse = new Mouse();
        USBDevice keyboard = new Keyboard();
        USBDevice webcam = new Webcam();
        
        Computer computer = new Computer();
        computer.connectUSB(mouse);
        computer.connectUSB(keyboard);
        computer.connectUSB(webcam);
    }
    
    // 接口作为参数类型
    public static void performFlying(Flyable flyable) {
        System.out.print("飞行表演：");
        flyable.fly();
    }
    
    public static void performSwimming(Swimmable swimmable) {
        System.out.print("游泳表演：");
        swimmable.swim();
    }
}

// ===== 接口：Flyable =====
interface Flyable {
    // 抽象方法（public abstract 可省略）
    void fly();
    
    // 常量（public static final 可省略）
    int MAX_ALTITUDE = 10000;
    
    // 默认方法（Java 8+）
    default void land() {
        System.out.println("正在降落...");
    }
    
    // 静态方法（Java 8+）
    static String getVersion() {
        return "Flyable v1.0";
    }
}

// ===== 接口：Swimmable =====
interface Swimmable {
    void swim();
    
    default void dive() {
        System.out.println("正在潜水...");
    }
    
    static String getVersion() {
        return "Swimmable v1.0";
    }
}

// ===== 接口：Soundable =====
interface Soundable {
    void makeSound();
}

// ===== 接口：Breatheable =====
interface Breatheable {
    default void breathe() {
        System.out.println("正在呼吸...");
    }
}

// ===== 实现 Flyable 的类 =====
class Bird3 implements Flyable {
    String name;
    
    public Bird3(String name) {
        this.name = name;
    }
    
    @Override
    public void fly() {
        System.out.println(name + " 展翅高飞！");
    }
}

class Airplane implements Flyable {
    String model;
    
    public Airplane(String model) {
        this.model = model;
    }
    
    @Override
    public void fly() {
        System.out.println(model + " 正在高空飞行！");
    }
}

// ===== 实现 Swimmable 的类 =====
class Fish implements Swimmable {
    String name;
    
    public Fish(String name) {
        this.name = name;
    }
    
    @Override
    public void swim() {
        System.out.println(name + " 在水中游动！");
    }
}

class Person2 implements Swimmable {
    String name;
    
    public Person2(String name) {
        this.name = name;
    }
    
    @Override
    public void swim() {
        System.out.println(name + " 正在游泳！");
    }
}

// ===== 实现多个接口的类 =====
class Duck implements Flyable, Swimmable, Soundable {
    String name;
    
    public Duck(String name) {
        this.name = name;
    }
    
    @Override
    public void fly() {
        System.out.println(name + " 飞向天空！");
    }
    
    @Override
    public void swim() {
        System.out.println(name + " 在水中游弋！");
    }
    
    @Override
    public void makeSound() {
        System.out.println(name + " 嘎嘎叫！");
    }
    
    public void quack() {
        System.out.println(name + " 嘎嘎嘎！");
    }
}

// ===== 实现多个接口的动物 =====
class Dog3 implements Soundable, Breatheable {
    String name;
    
    public Dog3(String name) {
        this.name = name;
    }
    
    @Override
    public void makeSound() {
        System.out.println(name + " 汪汪叫！");
    }
}

interface Animal3 extends Soundable, Breatheable {
    default void sleep() {
        System.out.println("正在睡觉...");
    }
}

// ===== Comparable 接口实现 =====
class Student2 implements Comparable<Student2> {
    String name;
    int score;
    
    public Student2(String name, int score) {
        this.name = name;
        this.score = score;
    }
    
    @Override
    public int compareTo(Student2 other) {
        // 按成绩从高到低排序
        return other.score - this.score;
    }
}

// ===== 挑战任务：USB 设备 =====
interface USBDevice {
    void connect();
    void disconnect();
    void transferData();
}

class Mouse implements USBDevice {
    @Override
    public void connect() {
        System.out.println("鼠标已连接");
    }
    
    @Override
    public void disconnect() {
        System.out.println("鼠标已断开");
    }
    
    @Override
    public void transferData() {
        System.out.println("鼠标正在传输数据...");
    }
}

class Keyboard implements USBDevice {
    @Override
    public void connect() {
        System.out.println("键盘已连接");
    }
    
    @Override
    public void disconnect() {
        System.out.println("键盘已断开");
    }
    
    @Override
    public void transferData() {
        System.out.println("键盘正在传输按键数据...");
    }
}

class Webcam implements USBDevice {
    @Override
    public void connect() {
        System.out.println("摄像头已连接");
    }
    
    @Override
    public void disconnect() {
        System.out.println("摄像头已断开");
    }
    
    @Override
    public void transferData() {
        System.out.println("摄像头正在传输视频数据...");
    }
}

class Computer {
    public void connectUSB(USBDevice device) {
        System.out.println("\n--- 连接 USB 设备 ---");
        device.connect();
        device.transferData();
    }
}
