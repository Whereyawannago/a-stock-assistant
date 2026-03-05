// Day 5: 循环语句（for, while, do-while）
// 任务：掌握各种循环的使用

import java.util.Scanner;

public class Day05_Loops {
    public static void main(String[] args) {
        
        // ===== 任务 1: for 循环基础 =====
        System.out.println("=== for 循环：打印 1-10 ===");
        for (int i = 1; i <= 10; i++) {
            System.out.print(i + " ");
        }
        System.out.println();
        
        
        // ===== 任务 2: for 循环：倒序 =====
        System.out.println("\n=== for 循环：倒序 10-1 ===");
        for (int i = 10; i >= 1; i--) {
            System.out.print(i + " ");
        }
        System.out.println();
        
        
        // ===== 任务 3: 九九乘法表 =====
        System.out.println("\n=== 九九乘法表 ===");
        for (int i = 1; i <= 9; i++) {
            for (int j = 1; j <= i; j++) {
                System.out.print(j + "×" + i + "=" + (i * j) + "\t");
            }
            System.out.println();
        }
        
        
        // ===== 任务 4: while 循环 =====
        System.out.println("\n=== while 循环：计算 1+2+...+100 ===");
        int sum = 0;
        int i = 1;
        while (i <= 100) {
            sum += i;
            i++;
        }
        System.out.println("总和：" + sum);
        
        
        // ===== 任务 5: do-while 循环 =====
        System.out.println("\n=== do-while 循环 ===");
        int num = 5;
        int count = 0;
        do {
            System.out.println("当前数字：" + num);
            num--;
            count++;
        } while (num > 0);
        System.out.println("循环执行了 " + count + " 次");
        
        
        // ===== 任务 6: break 语句 =====
        System.out.println("\n=== break 练习：找到第一个能被 7 整除的数 ===");
        for (int j = 1; j <= 50; j++) {
            if (j % 7 == 0) {
                System.out.println("找到了：" + j);
                break;  // 找到后退出循环
            }
        }
        
        
        // ===== 任务 7: continue 语句 =====
        System.out.println("\n=== continue 练习：打印 1-10 中的奇数 ===");
        for (int k = 1; k <= 10; k++) {
            if (k % 2 == 0) {
                continue;  // 跳过偶数
            }
            System.out.print(k + " ");
        }
        System.out.println();
        
        
        // ===== 任务 8: 嵌套循环：打印图案 =====
        System.out.println("\n=== 嵌套循环：打印三角形 ===");
        for (int row = 1; row <= 5; row++) {
            // 打印空格
            for (int space = 1; space <= 5 - row; space++) {
                System.out.print(" ");
            }
            // 打印星号
            for (int star = 1; star <= 2 * row - 1; star++) {
                System.out.print("*");
            }
            System.out.println();
        }
        
        
        // ===== 🎯 挑战任务 1：猜数字游戏 =====
        System.out.println("\n=== 挑战任务：猜数字游戏 ===");
        
        int targetNumber = (int) (Math.random() * 100) + 1;  // 1-100 的随机数
        int guessCount = 0;
        int maxGuesses = 7;
        
        Scanner scanner = new Scanner(System.in);
        boolean hasGuessed = false;
        
        System.out.println("我想了一个 1-100 之间的数字，你有 " + maxGuesses + " 次机会猜中它！");
        
        while (guessCount < maxGuesses) {
            System.out.print("第 " + (guessCount + 1) + " 次猜测，请输入：");
            int guess = scanner.nextInt();
            guessCount++;
            
            if (guess == targetNumber) {
                System.out.println("🎉 恭喜你！猜对了！答案就是 " + targetNumber);
                System.out.println("你用了 " + guessCount + " 次猜中");
                hasGuessed = true;
                break;
            } else if (guess < targetNumber) {
                System.out.println("太小了！再试试~");
            } else {
                System.out.println("太大了！再试试~");
            }
        }
        
        if (!hasGuessed) {
            System.out.println("😅 很遗憾，机会用完了。正确答案是：" + targetNumber);
        }
        
        
        // ===== 🎯 挑战任务 2：判断素数 =====
        System.out.println("\n=== 挑战任务：找出 1-50 之间的所有素数 ===");
        
        int primeCount = 0;
        for (int n = 2; n <= 50; n++) {
            boolean isPrime = true;
            
            for (int divisor = 2; divisor <= Math.sqrt(n); divisor++) {
                if (n % divisor == 0) {
                    isPrime = false;
                    break;
                }
            }
            
            if (isPrime) {
                System.out.print(n + " ");
                primeCount++;
            }
        }
        System.out.println("\n共有 " + primeCount + " 个素数");
        
        scanner.close();
    }
}
