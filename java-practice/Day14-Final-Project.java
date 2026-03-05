// Day 14: 综合项目 - 图书管理系统
// 任务：综合运用两周所学知识，完成一个完整的面向对象项目

import java.util.ArrayList;
import java.util.Scanner;

public class Day14_Final_Project {
    
    // ===== Book 类 =====
    static class Book {
        private String title;
        private String author;
        private String isbn;
        private double price;
        private boolean isBorrowed;
        
        public Book(String title, String author, String isbn, double price) {
            this.title = title;
            this.author = author;
            this.isbn = isbn;
            this.price = price;
            this.isBorrowed = false;
        }
        
        public String getTitle() { return title; }
        public String getAuthor() { return author; }
        public String getIsbn() { return isbn; }
        public double getPrice() { return price; }
        public boolean isBorrowed() { return isBorrowed; }
        
        public void borrow() {
            if (isBorrowed) {
                System.out.println("《" + title + "》已被借出");
            } else {
                isBorrowed = true;
                System.out.println("《" + title + "》借出成功");
            }
        }
        
        public void returnBook() {
            if (isBorrowed) {
                isBorrowed = false;
                System.out.println("《" + title + "》已归还");
            } else {
                System.out.println("《" + title + "》未被借出");
            }
        }
        
        public void display() {
            String status = isBorrowed ? "已借出" : "可借阅";
            System.out.printf("《%-20s》 %-15s ISBN:%-13s ¥%-6.2f [%s]%n", 
                            truncate(title, 20), author, isbn, price, status);
        }
        
        private String truncate(String str, int maxLen) {
            if (str.length() <= maxLen) return str;
            return str.substring(0, maxLen - 3) + "...";
        }
    }
    
    // ===== Library 类 =====
    static class Library {
        private String name;
        private ArrayList<Book> books;
        
        public Library(String name) {
            this.name = name;
            this.books = new ArrayList<>();
        }
        
        public void addBook(Book book) {
            books.add(book);
            System.out.println("✓ 已添加：《" + book.getTitle() + "》");
        }
        
        public void displayAllBooks() {
            if (books.isEmpty()) {
                System.out.println("图书馆暂无藏书");
                return;
            }
            
            System.out.println("\n╔════════════════════════════════════════════════════════════════╗");
            System.out.printf("║  %-18s  %-15s  %-13s  %-6s  %-5s  ║%n", "书名", "作者", "ISBN", "价格", "状态");
            System.out.println("╠════════════════════════════════════════════════════════════════╣");
            
            for (Book book : books) {
                System.out.print("║  ");
                book.display();
                System.out.print("                              ║");
                System.out.println();
            }
            System.out.println("╚════════════════════════════════════════════════════════════════╝");
            System.out.println("总藏书量：" + books.size() + " 本");
        }
        
        public Book searchByTitle(String title) {
            for (Book book : books) {
                if (book.getTitle().contains(title)) {
                    return book;
                }
            }
            return null;
        }
        
        public Book searchByIsbn(String isbn) {
            for (Book book : books) {
                if (book.getIsbn().equals(isbn)) {
                    return book;
                }
            }
            return null;
        }
        
        public void borrowBook(String title) {
            Book book = searchByTitle(title);
            if (book == null) {
                System.out.println("✗ 未找到图书：《" + title + "》");
            } else {
                book.borrow();
            }
        }
        
        public void returnBook(String title) {
            Book book = searchByTitle(title);
            if (book == null) {
                System.out.println("✗ 未找到图书：《" + title + "》");
            } else {
                book.returnBook();
            }
        }
        
        public void displayAvailableBooks() {
            System.out.println("\n=== 可借阅图书 ===");
            boolean found = false;
            for (Book book : books) {
                if (!book.isBorrowed()) {
                    book.display();
                    found = true;
                }
            }
            if (!found) {
                System.out.println("暂无可借阅图书");
            }
        }
        
        public void displayBorrowedBooks() {
            System.out.println("\n=== 已借出图书 ===");
            boolean found = false;
            for (Book book : books) {
                if (book.isBorrowed()) {
                    book.display();
                    found = true;
                }
            }
            if (!found) {
                System.out.println("暂无已借出图书");
            }
        }
    }
    
    public static void main(String[] args) {
        Scanner scanner = new Scanner(System.in);
        Library library = new Library("OpenClaw 图书馆");
        
        // 预置一些图书
        library.addBook(new Book("Java 编程思想", "Bruce Eckel", "978-7-111-21382", 89.00));
        library.addBook(new Book("Effective Java", "Joshua Bloch", "978-0-13-468599", 65.00));
        library.addBook(new Book("深入理解 JVM", "周志明", "978-7-111-56677", 79.00));
        library.addBook(new Book("算法导论", "Thomas H. Cormen", "978-0-262-03384", 128.00));
        library.addBook(new Book("设计模式", "Erich Gamma", "978-7-111-07575", 59.00));
        
        System.out.println("╔════════════════════════════════════════╗");
        System.out.println("║     图书管理系统 v1.0                  ║");
        System.out.println("║     欢迎使用！                         ║");
        System.out.println("╚════════════════════════════════════════╝");
        
        boolean running = true;
        
        while (running) {
            displayMenu();
            System.out.print("请选择操作（1-8）：");
            
            String input = scanner.nextLine();
            int choice;
            
            try {
                choice = Integer.parseInt(input);
            } catch (NumberFormatException e) {
                System.out.println("✗ 请输入有效的数字！");
                continue;
            }
            
            switch (choice) {
                case 1:  // 显示所有图书
                    library.displayAllBooks();
                    break;
                    
                case 2:  // 添加图书
                    System.out.print("请输入书名：");
                    String title = scanner.nextLine();
                    
                    System.out.print("请输入作者：");
                    String author = scanner.nextLine();
                    
                    System.out.print("请输入 ISBN：");
                    String isbn = scanner.nextLine();
                    
                    System.out.print("请输入价格：");
                    double price;
                    try {
                        price = Double.parseDouble(scanner.nextLine());
                        if (price < 0) {
                            System.out.println("✗ 价格不能为负数！");
                            break;
                        }
                    } catch (NumberFormatException e) {
                        System.out.println("✗ 价格格式错误！");
                        break;
                    }
                    
                    library.addBook(new Book(title, author, isbn, price));
                    break;
                    
                case 3:  // 查找图书
                    System.out.println("查找方式：1. 按书名  2. 按 ISBN");
                    System.out.print("请选择：");
                    String searchType = scanner.nextLine();
                    
                    if (searchType.equals("1")) {
                        System.out.print("请输入书名关键词：");
                        String keyword = scanner.nextLine();
                        Book book = library.searchByTitle(keyword);
                        if (book != null) {
                            System.out.println("找到图书：");
                            book.display();
                        } else {
                            System.out.println("✗ 未找到相关图书");
                        }
                    } else if (searchType.equals("2")) {
                        System.out.print("请输入 ISBN：");
                        String isbnSearch = scanner.nextLine();
                        Book book = library.searchByIsbn(isbnSearch);
                        if (book != null) {
                            System.out.println("找到图书：");
                            book.display();
                        } else {
                            System.out.println("✗ 未找到该 ISBN 的图书");
                        }
                    } else {
                        System.out.println("✗ 无效选项");
                    }
                    break;
                    
                case 4:  // 借书
                    System.out.print("请输入要借阅的书名：");
                    String borrowTitle = scanner.nextLine();
                    library.borrowBook(borrowTitle);
                    break;
                    
                case 5:  // 还书
                    System.out.print("请输入要归还的书名：");
                    String returnTitle = scanner.nextLine();
                    library.returnBook(returnTitle);
                    break;
                    
                case 6:  // 显示可借阅图书
                    library.displayAvailableBooks();
                    break;
                    
                case 7:  // 显示已借出图书
                    library.displayBorrowedBooks();
                    break;
                    
                case 8:  // 退出
                    System.out.println("\n感谢使用图书管理系统，再见！👋");
                    running = false;
                    break;
                    
                default:
                    System.out.println("✗ 无效选项，请重新选择");
            }
            
            if (running) {
                System.out.println("\n按回车键继续...");
                scanner.nextLine();
            }
        }
        
        scanner.close();
    }
    
    private static void displayMenu() {
        System.out.println("\n╔════════════════════════════════════════╗");
        System.out.println("║              主菜单                    ║");
        System.out.println("╠════════════════════════════════════════╣");
        System.out.println("║  1. 显示所有图书                       ║");
        System.out.println("║  2. 添加图书                           ║");
        System.out.println("║  3. 查找图书                           ║");
        System.out.println("║  4. 借书                               ║");
        System.out.println("║  5. 还书                               ║");
        System.out.println("║  6. 显示可借阅图书                     ║");
        System.out.println("║  7. 显示已借出图书                     ║");
        System.out.println("║  8. 退出系统                           ║");
        System.out.println("╚════════════════════════════════════════╝");
    }
}

/*
 * 🎉 恭喜你完成 Java 两周快速入门！
 * 
 * 你已经学习了：
 * ✓ 基础语法（变量、运算符、控制流程）
 * ✓ 数组与集合
 * ✓ 面向对象（类、对象、封装、继承、多态）
 * ✓ 接口与抽象类
 * ✓ 异常处理
 * 
 * 接下来可以学习：
 * - 集合框架（ArrayList, HashMap, etc.）
 * - IO 流
 * - 多线程
 * - 网络编程
 * - 数据库连接（JDBC）
 * - Spring 框架
 * 
 * 继续加油！💪
 */
