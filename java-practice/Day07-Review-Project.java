// Day 7: 第一周复习项目 - 学生成绩管理系统
// 任务：综合运用前 6 天所学，完成一个完整的小项目

import java.util.Scanner;

public class Day07_Review_Project {
    
    // 定义学生类
    static class Student {
        String name;
        int score;
        String grade;
        
        public Student(String name, int score) {
            this.name = name;
            this.score = score;
            this.grade = calculateGrade(score);
        }
        
        private String calculateGrade(int score) {
            if (score >= 90) return "A";
            else if (score >= 80) return "B";
            else if (score >= 70) return "C";
            else if (score >= 60) return "D";
            else return "F";
        }
        
        public void display() {
            System.out.printf("%-15s %5d 分  等级：%s%n", name, score, grade);
        }
    }
    
    public static void main(String[] args) {
        Scanner scanner = new Scanner(System.in);
        Student[] students = new Student[100];  // 最多支持 100 个学生
        int studentCount = 0;
        
        System.out.println("╔════════════════════════════════════════╗");
        System.out.println("║     学生成绩管理系统 v1.0              ║");
        System.out.println("╚════════════════════════════════════════╝");
        
        boolean running = true;
        
        while (running) {
            displayMenu();
            System.out.print("请选择操作（1-6）：");
            int choice = scanner.nextInt();
            
            switch (choice) {
                case 1:  // 添加学生
                    if (studentCount < students.length) {
                        scanner.nextLine(); // 消耗换行符
                        System.out.print("请输入学生姓名：");
                        String name = scanner.nextLine();
                        
                        System.out.print("请输入成绩（0-100）：");
                        int score = scanner.nextInt();
                        
                        if (score >= 0 && score <= 100) {
                            students[studentCount] = new Student(name, score);
                            studentCount++;
                            System.out.println("✓ 添加成功！");
                        } else {
                            System.out.println("✗ 成绩必须在 0-100 之间！");
                        }
                    } else {
                        System.out.println("✗ 学生数量已达上限！");
                    }
                    break;
                    
                case 2:  // 显示所有学生
                    if (studentCount == 0) {
                        System.out.println("暂无学生记录");
                    } else {
                        System.out.println("\n╔════════════════════════════════════════╗");
                        System.out.printf("║  %-13s %5s  %6s  ║%n", "姓名", "成绩", "等级");
                        System.out.println("╠════════════════════════════════════════╣");
                        for (int i = 0; i < studentCount; i++) {
                            System.out.print("║  ");
                            students[i].display();
                            System.out.print("║");
                            System.out.println();
                        }
                        System.out.println("╚════════════════════════════════════════╝");
                    }
                    break;
                    
                case 3:  // 统计信息
                    if (studentCount == 0) {
                        System.out.println("暂无学生记录");
                    } else {
                        int total = 0;
                        int highest = students[0].score;
                        int lowest = students[0].score;
                        int[] gradeCount = new int[5];  // A, B, C, D, F
                        
                        for (int i = 0; i < studentCount; i++) {
                            total += students[i].score;
                            if (students[i].score > highest) highest = students[i].score;
                            if (students[i].score < lowest) lowest = students[i].score;
                            
                            switch (students[i].grade) {
                                case "A": gradeCount[0]++; break;
                                case "B": gradeCount[1]++; break;
                                case "C": gradeCount[2]++; break;
                                case "D": gradeCount[3]++; break;
                                case "F": gradeCount[4]++; break;
                            }
                        }
                        
                        double average = (double) total / studentCount;
                        
                        System.out.println("\n╔════════════════════════════════════════╗");
                        System.out.println("║           统计信息                    ║");
                        System.out.println("╠════════════════════════════════════════╣");
                        System.out.printf("║  学生总数：%d 人                   ║%n", studentCount);
                        System.out.printf("║  平均分：%.2f 分                   ║%n", average);
                        System.out.printf("║  最高分：%d 分                     ║%n", highest);
                        System.out.printf("║  最低分：%d 分                     ║%n", lowest);
                        System.out.println("╠════════════════════════════════════════╣");
                        System.out.printf("║  A (≥90): %d 人  B (80-89): %d 人    ║%n", gradeCount[0], gradeCount[1]);
                        System.out.printf("║  C (70-79): %d 人  D (60-69): %d 人    ║%n", gradeCount[2], gradeCount[3]);
                        System.out.printf("║  F (<60): %d 人                       ║%n", gradeCount[4]);
                        System.out.println("╚════════════════════════════════════════╝");
                    }
                    break;
                    
                case 4:  // 查找学生
                    scanner.nextLine();
                    System.out.print("请输入要查找的学生姓名：");
                    String searchName = scanner.nextLine();
                    boolean found = false;
                    
                    for (int i = 0; i < studentCount; i++) {
                        if (students[i].name.equals(searchName)) {
                            System.out.println("\n找到学生：");
                            students[i].display();
                            found = true;
                            break;
                        }
                    }
                    
                    if (!found) {
                        System.out.println("未找到该学生");
                    }
                    break;
                    
                case 5:  // 清空所有
                    System.out.print("确定要清空所有记录吗？(y/n)：");
                    String confirm = scanner.next();
                    if (confirm.equalsIgnoreCase("y")) {
                        studentCount = 0;
                        System.out.println("✓ 已清空所有记录");
                    }
                    break;
                    
                case 6:  // 退出
                    System.out.println("感谢使用，再见！👋");
                    running = false;
                    break;
                    
                default:
                    System.out.println("✗ 无效选项，请重新选择");
            }
            
            if (running && choice >= 1 && choice <= 5) {
                System.out.println("\n按回车键继续...");
                scanner.nextLine();
                scanner.nextLine();
            }
        }
        
        scanner.close();
    }
    
    private static void displayMenu() {
        System.out.println("\n╔════════════════════════════════════════╗");
        System.out.println("║              主菜单                    ║");
        System.out.println("╠════════════════════════════════════════╣");
        System.out.println("║  1. 添加学生成绩                       ║");
        System.out.println("║  2. 显示所有学生                       ║");
        System.out.println("║  3. 统计信息                           ║");
        System.out.println("║  4. 查找学生                           ║");
        System.out.println("║  5. 清空所有记录                       ║");
        System.out.println("║  6. 退出系统                           ║");
        System.out.println("╚════════════════════════════════════════╝");
    }
}
