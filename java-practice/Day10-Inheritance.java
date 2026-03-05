// Day 10: 继承
// 任务：理解 extends、方法重写、super 关键字

public class Day10_Inheritance {
    public static void main(String[] args) {
        
        // ===== 任务 1: 基本的继承 =====
        System.out.println("=== 动物继承体系 ===");
        
        Animal animal1 = new Animal("未知动物", 5);
        animal1.eat();
        animal1.sleep();
        
        Dog dog1 = new Dog("大黄", 3, "金毛");
        dog1.eat();      // 继承的方法
        dog1.sleep();    // 继承的方法
        dog1.bark();     // 自己的方法
        
        Cat cat1 = new Cat("咪咪", 2, "波斯猫");
        cat1.eat();
        cat1.sleep();
        cat1.meow();
        
        
        // ===== 任务 2: 方法重写（@Override）=====
        System.out.println("\n=== 方法重写测试 ===");
        
        Animal animal2 = new Animal("动物", 1);
        Dog dog2 = new Dog("小黑", 2, "哈士奇");
        
        System.out.println("Animal 的声音：");
        animal2.makeSound();
        
        System.out.println("Dog 的声音：");
        dog2.makeSound();  // 重写了父类方法
        
        
        // ===== 任务 3: super 关键字 =====
        System.out.println("\n=== super 关键字测试 ===");
        
        Bird bird1 = new Bird("鹦鹉", 1, true);
        bird1.displayInfo();
        
        
        // ===== 任务 4: 继承层次结构 =====
        System.out.println("\n=== 员工继承体系 ===");
        
        Employee emp1 = new Employee("张三", 30, 5000.0);
        Manager mgr1 = new Manager("李四", 35, 8000.0, "技术部");
        Developer dev1 = new Developer("王五", 28, 6000.0, "Java");
        
        emp1.work();
        mgr1.work();
        dev1.work();
        
        System.out.println("\n经理信息：");
        mgr1.displayInfo();
        
        System.out.println("\n开发者信息：");
        dev1.displayInfo();
        
        
        // ===== 🎯 挑战任务：图形继承体系 =====
        System.out.println("\n=== 挑战任务：图形类 ===");
        
        Shape circle = new Circle(5.0);
        Shape rectangle = new Rectangle(4.0, 6.0);
        
        System.out.println("圆形面积：" + circle.calculateArea());
        System.out.println("矩形面积：" + rectangle.calculateArea());
    }
}

// ===== 父类：Animal =====
class Animal {
    protected String name;
    protected int age;
    
    public Animal(String name, int age) {
        this.name = name;
        this.age = age;
        System.out.println("Animal 构造方法被调用");
    }
    
    public void eat() {
        System.out.println(name + " 正在吃东西");
    }
    
    public void sleep() {
        System.out.println(name + " 正在睡觉");
    }
    
    public void makeSound() {
        System.out.println(name + " 发出声音");
    }
}

// ===== 子类：Dog =====
class Dog extends Animal {
    private String breed;
    
    public Dog(String name, int age, String breed) {
        super(name, age);  // 调用父类构造方法
        this.breed = breed;
        System.out.println("Dog 构造方法被调用");
    }
    
    // 方法重写
    @Override
    public void makeSound() {
        System.out.println(name + " 汪汪叫！");
    }
    
    // 自己的方法
    public void bark() {
        System.out.println(name + "（" + breed + "）正在汪汪叫！");
    }
    
    @Override
    public void eat() {
        System.out.println(name + " 正在吃骨头");
    }
}

// ===== 子类：Cat =====
class Cat extends Animal {
    private String breed;
    
    public Cat(String name, int age, String breed) {
        super(name, age);
        this.breed = breed;
    }
    
    @Override
    public void makeSound() {
        System.out.println(name + " 喵喵叫！");
    }
    
    public void meow() {
        System.out.println(name + "（" + breed + "）正在喵喵叫！");
    }
}

// ===== 子类：Bird =====
class Bird extends Animal {
    private boolean canFly;
    
    public Bird(String name, int age, boolean canFly) {
        super(name, age);
        this.canFly = canFly;
    }
    
    @Override
    public void makeSound() {
        System.out.println(name + " 叽叽喳喳！");
    }
    
    public void fly() {
        if (canFly) {
            System.out.println(name + " 正在飞翔！");
        } else {
            System.out.println(name + " 不会飞");
        }
    }
    
    public void displayInfo() {
        System.out.println("名字：" + name + "，年龄：" + age + "，会飞：" + canFly);
    }
}

// ===== 员工类体系 =====
class Employee {
    protected String name;
    protected int age;
    protected double salary;
    
    public Employee(String name, int age, double salary) {
        this.name = name;
        this.age = age;
        this.salary = salary;
    }
    
    public void work() {
        System.out.println(name + " 正在工作");
    }
    
    public void displayInfo() {
        System.out.println("姓名：" + name + "，年龄：" + age + "，薪水：" + salary);
    }
}

class Manager extends Employee {
    private String department;
    
    public Manager(String name, int age, double salary, String department) {
        super(name, age, salary);
        this.department = department;
    }
    
    @Override
    public void work() {
        System.out.println(name + " 正在管理 " + department + " 部门");
    }
    
    @Override
    public void displayInfo() {
        super.displayInfo();
        System.out.println("部门：" + department);
    }
}

class Developer extends Employee {
    private String programmingLanguage;
    
    public Developer(String name, int age, double salary, String programmingLanguage) {
        super(name, age, salary);
        this.programmingLanguage = programmingLanguage;
    }
    
    @Override
    public void work() {
        System.out.println(name + " 正在用 " + programmingLanguage + " 写代码");
    }
    
    @Override
    public void displayInfo() {
        super.displayInfo();
        System.out.println("编程语言：" + programmingLanguage);
    }
}

// ===== 图形类体系（挑战任务）=====
class Shape {
    protected String name;
    
    public Shape(String name) {
        this.name = name;
    }
    
    public double calculateArea() {
        return 0;
    }
}

class Circle extends Shape {
    private double radius;
    
    public Circle(double radius) {
        super("圆形");
        this.radius = radius;
    }
    
    @Override
    public double calculateArea() {
        return Math.PI * radius * radius;
    }
}

class Rectangle extends Shape {
    private double width;
    private double height;
    
    public Rectangle(double width, double height) {
        super("矩形");
        this.width = width;
        this.height = height;
    }
    
    @Override
    public double calculateArea() {
        return width * height;
    }
}
