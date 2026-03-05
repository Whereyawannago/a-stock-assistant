// Day 6: 数组
// 任务：掌握数组的声明、初始化和常用操作

import java.util.Arrays;
import java.util.Scanner;

public class Day06_Arrays {
    public static void main(String[] args) {
        
        // ===== 任务 1: 数组声明与初始化 =====
        System.out.println("=== 数组的声明与初始化 ===");
        
        // 方式 1: 声明后初始化
        int[] numbers1 = new int[5];
        numbers1[0] = 10;
        numbers1[1] = 20;
        numbers1[2] = 30;
        numbers1[3] = 40;
        numbers1[4] = 50;
        
        // 方式 2: 声明时初始化
        int[] numbers2 = {1, 2, 3, 4, 5};
        
        // 方式 3: 匿名数组
        int[] numbers3 = new int[]{100, 200, 300};
        
        System.out.println("numbers2: " + Arrays.toString(numbers2));
        System.out.println("数组长度：" + numbers2.length);
        
        
        // ===== 任务 2: 遍历数组 =====
        System.out.println("\n=== 遍历数组 ===");
        
        String[] fruits = {"苹果", "香蕉", "橙子", "葡萄", "西瓜"};
        
        // 方式 1: 普通 for 循环
        System.out.print("普通 for 循环：");
        for (int i = 0; i < fruits.length; i++) {
            System.out.print(fruits[i] + " ");
        }
        System.out.println();
        
        // 方式 2: 增强 for 循环（for-each）
        System.out.print("增强 for 循环：");
        for (String fruit : fruits) {
            System.out.print(fruit + " ");
        }
        System.out.println();
        
        
        // ===== 任务 3: 数组最大值和最小值 =====
        System.out.println("\n=== 查找最大值和最小值 ===");
        
        int[] scores = {85, 92, 78, 96, 88, 72, 95, 89};
        int max = scores[0];
        int min = scores[0];
        
        for (int score : scores) {
            if (score > max) {
                max = score;
            }
            if (score < min) {
                min = score;
            }
        }
        
        System.out.println("成绩数组：" + Arrays.toString(scores));
        System.out.println("最高分：" + max);
        System.out.println("最低分：" + min);
        
        
        // ===== 任务 4: 数组求和与平均值 =====
        System.out.println("\n=== 求和与平均值 ===");
        
        double sum = 0;
        for (int score : scores) {
            sum += score;
        }
        double average = sum / scores.length;
        
        System.out.println("总分：" + sum);
        System.out.println("平均分：" + String.format("%.2f", average));
        
        
        // ===== 任务 5: 数组排序 =====
        System.out.println("\n=== 数组排序 ===");
        
        int[] unsorted = {64, 34, 25, 12, 22, 11, 90};
        System.out.println("排序前：" + Arrays.toString(unsorted));
        
        // 使用 Arrays.sort()
        Arrays.sort(unsorted);
        System.out.println("排序后：" + Arrays.toString(unsorted));
        
        
        // ===== 任务 6: 冒泡排序（手动实现）=====
        System.out.println("\n=== 冒泡排序练习 ===");
        
        int[] arr = {5, 2, 9, 1, 7, 6, 3};
        System.out.println("排序前：" + Arrays.toString(arr));
        
        // 冒泡排序
        for (int i = 0; i < arr.length - 1; i++) {
            for (int j = 0; j < arr.length - 1 - i; j++) {
                if (arr[j] > arr[j + 1]) {
                    // 交换
                    int temp = arr[j];
                    arr[j] = arr[j + 1];
                    arr[j + 1] = temp;
                }
            }
        }
        
        System.out.println("排序后：" + Arrays.toString(arr));
        
        
        // ===== 任务 7: 二维数组 =====
        System.out.println("\n=== 二维数组 ===");
        
        int[][] matrix = {
            {1, 2, 3},
            {4, 5, 6},
            {7, 8, 9}
        };
        
        System.out.println("3x3 矩阵：");
        for (int i = 0; i < matrix.length; i++) {
            for (int j = 0; j < matrix[i].length; j++) {
                System.out.print(matrix[i][j] + " ");
            }
            System.out.println();
        }
        
        
        // ===== 任务 8: 数组复制 =====
        System.out.println("\n=== 数组复制 ===");
        
        int[] original = {1, 2, 3, 4, 5};
        
        // 方式 1: System.arraycopy
        int[] copy1 = new int[original.length];
        System.arraycopy(original, 0, copy1, 0, original.length);
        
        // 方式 2: Arrays.copyOf
        int[] copy2 = Arrays.copyOf(original, original.length);
        
        // 方式 3: clone
        int[] copy3 = original.clone();
        
        System.out.println("原数组：" + Arrays.toString(original));
        System.out.println("复制 1：" + Arrays.toString(copy1));
        System.out.println("复制 2：" + Arrays.toString(copy2));
        System.out.println("复制 3：" + Arrays.toString(copy3));
        
        
        // ===== 🎯 挑战任务 1：学生成绩管理 =====
        System.out.println("\n=== 挑战任务：学生成绩管理 ===");
        
        Scanner scanner = new Scanner(System.in);
        
        System.out.print("请输入学生人数：");
        int studentCount = scanner.nextInt();
        
        String[] names = new String[studentCount];
        int[] studentScores = new int[studentCount];
        
        // 输入成绩
        for (int i = 0; i < studentCount; i++) {
            System.out.print("请输入第 " + (i + 1) + " 个学生的姓名：");
            scanner.nextLine(); // 消耗换行符
            names[i] = scanner.nextLine();
            
            System.out.print("请输入 " + names[i] + " 的成绩：");
            studentScores[i] = scanner.nextInt();
        }
        
        // 输出结果
        System.out.println("\n=== 成绩报表 ===");
        for (int i = 0; i < studentCount; i++) {
            String grade;
            if (studentScores[i] >= 90) grade = "A";
            else if (studentScores[i] >= 80) grade = "B";
            else if (studentScores[i] >= 70) grade = "C";
            else if (studentScores[i] >= 60) grade = "D";
            else grade = "F";
            
            System.out.println(names[i] + ": " + studentScores[i] + " 分 (等级：" + grade + ")");
        }
        
        // 计算统计
        int total = 0;
        int highest = studentScores[0];
        int lowest = studentScores[0];
        
        for (int score : studentScores) {
            total += score;
            if (score > highest) highest = score;
            if (score < lowest) lowest = score;
        }
        
        System.out.println("\n平均分：" + String.format("%.2f", (double) total / studentCount));
        System.out.println("最高分：" + highest);
        System.out.println("最低分：" + lowest);
        
        scanner.close();
    }
}
