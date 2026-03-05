// Day 4: 条件语句（if-else, switch-case）
// 任务：练习条件判断逻辑

import java.util.Scanner;

public class Day04_Conditionals {
    public static void main(String[] args) {
        
        // ===== 任务 1: 简单的 if-else =====
        int age = 18;
        
        System.out.println("=== 简单的 if-else ===");
        if (age >= 18) {
            System.out.println("你已成年");
        } else {
            System.out.println("你未成年");
        }
        
        
        // ===== 任务 2: if-else if-else 链 =====
        int score = 85;
        
        System.out.println("\n=== 成绩等级判定 ===");
        System.out.println("分数：" + score);
        
        if (score >= 90) {
            System.out.println("等级：A（优秀）");
        } else if (score >= 80) {
            System.out.println("等级：B（良好）");
        } else if (score >= 70) {
            System.out.println("等级：C（中等）");
        } else if (score >= 60) {
            System.out.println("等级：D（及格）");
        } else {
            System.out.println("等级：F（不及格）");
        }
        
        
        // ===== 任务 3: 嵌套 if =====
        boolean isWeekend = false;
        int hour = 10;
        
        System.out.println("\n=== 嵌套 if ===");
        if (isWeekend) {
            System.out.println("今天是周末");
            if (hour >= 10) {
                System.out.println("可以睡个懒觉了！");
            }
        } else {
            System.out.println("今天是工作日");
            if (hour >= 9) {
                System.out.println("该开始工作了！");
            }
        }
        
        
        // ===== 任务 4: switch-case =====
        int dayOfWeek = 3;
        
        System.out.println("\n=== switch-case 练习 ===");
        System.out.println("今天是星期：" + dayOfWeek);
        
        switch (dayOfWeek) {
            case 1:
                System.out.println("星期一 - 新的开始！");
                break;
            case 2:
                System.out.println("星期二 - 继续努力！");
                break;
            case 3:
                System.out.println("星期三 - 一周过半！");
                break;
            case 4:
                System.out.println("星期四 - 坚持住！");
                break;
            case 5:
                System.out.println("星期五 - 马上周末了！");
                break;
            case 6:
            case 7:
                System.out.println("周末 - 好好休息！");
                break;
            default:
                System.out.println("无效的日期");
        }
        
        
        // ===== 任务 5: switch 表达式（Java 14+）=====
        String month = "March";
        String season = switch (month) {
            case "March", "April", "May" -> "春季";
            case "June", "July", "August" -> "夏季";
            case "September", "October", "November" -> "秋季";
            case "December", "January", "February" -> "冬季";
            default -> "未知";
        };
        
        System.out.println("\n=== switch 表达式 ===");
        System.out.println(month + " 属于 " + season);
        
        
        // ===== 🎯 挑战任务：用户交互程序 =====
        
        Scanner scanner = new Scanner(System.in);
        
        System.out.println("\n=== 挑战任务：菜单选择系统 ===");
        System.out.println("请选择操作：");
        System.out.println("1. 查看个人信息");
        System.out.println("2. 计算BMI");
        System.out.println("3. 判断闰年");
        System.out.println("4. 退出");
        
        System.out.print("请输入选项（1-4）：");
        int choice = scanner.nextInt();
        
        switch (choice) {
            case 1:
                System.out.print("请输入你的名字：");
                scanner.nextLine(); // 消耗换行符
                String name = scanner.nextLine();
                System.out.println("你好，" + name + "！欢迎学习 Java！");
                break;
                
            case 2:
                System.out.print("请输入身高（米）：");
                double height = scanner.nextDouble();
                System.out.print("请输入体重（公斤）：");
                double weight = scanner.nextDouble();
                double bmi = weight / (height * height);
                System.out.println("你的 BMI 是：" + String.format("%.2f", bmi));
                
                if (bmi < 18.5) {
                    System.out.println("体重偏轻");
                } else if (bmi < 24) {
                    System.out.println("体重正常");
                } else if (bmi < 28) {
                    System.out.println("体重偏重");
                } else {
                    System.out.println("肥胖");
                }
                break;
                
            case 3:
                System.out.print("请输入年份：");
                int year = scanner.nextInt();
                boolean isLeapYear = (year % 4 == 0 && year % 100 != 0) || (year % 400 == 0);
                System.out.println(year + "年 " + (isLeapYear ? "是" : "不是") + "闰年");
                break;
                
            case 4:
                System.out.println("再见！");
                break;
                
            default:
                System.out.println("无效选项！");
        }
        
        scanner.close();
    }
}
