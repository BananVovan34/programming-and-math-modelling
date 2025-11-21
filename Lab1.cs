using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;

namespace ProgrammingAndMathModeling;

public class Lab1
{
    public static double Function(double x)
    {
        if (x >= 0.4 && x <= 0.6)
            return 100.0 * (x - 0.4) * (0.6 - x);
        return 0.0;
    }

    public static void Test()
    {
        double L = 1.0; // длина области
        double Tmax = 4.0; // максимальное время
        double h = 0.01; // шаг по пространству
        double dt = 0.00005; // шаг по времени

        int N = (int)(L / h) + 1; // количество узлов по пространству
        int M = (int)(Tmax / dt) + 1; // количество шагов по времени

        if (dt > h * h / 2.0)
        {
            Console.WriteLine("Внимание: dt нарушает условие устойчивости!");
            Console.WriteLine($"Рекомендуется dt <= {h * h / 2.0}, текущее dt = {dt}");
        }

        double[] x = new double[N];
        for (int i = 0; i < N; i++) x[i] = i * h;

        double[] Tprev = new double[N];
        double[] Tnext = new double[N];

        for (int i = 0; i < N; i++) Tprev[i] = 0.0;

        List<int> saveSteps = new List<int>();
        for (int k = 0; k <= 10; k++) saveSteps.Add(k * (M - 1) / 10);

        Dictionary<int, double[]> snapshots = new Dictionary<int, double[]>();

        for (int n = 0; n < M - 1; n++)
        {
            for (int i = 1; i < N - 1; i++)
            {
                double lap = (Tprev[i - 1] - 2 * Tprev[i] + Tprev[i + 1]) / (h * h);
                Tnext[i] = Tprev[i] + dt * (lap + Function(x[i]));
            }

            double lap0 = (Tprev[1] - 2 * Tprev[0] + Tprev[1]) / (h * h);
            Tnext[0] = Tprev[0] + dt * (lap0 + Function(x[0]));

            double lapN = (Tprev[N - 2] - 2 * Tprev[N - 1] + Tprev[N - 2]) / (h * h);
            Tnext[N - 1] = Tprev[N - 1] + dt * (lapN + Function(x[N - 1]));

            if (saveSteps.Contains(n))
                snapshots[n] = (double[])Tprev.Clone();

            Array.Copy(Tnext, Tprev, N);
        }

        snapshots[M - 1] = (double[])Tprev.Clone();

        try
        {
            string filePath = "heat_variant7.csv";
            using (StreamWriter sw = new StreamWriter(filePath))
            {
                sw.Write("x");
                foreach (var step in saveSteps)
                    sw.Write($",t={step * dt:F4}");
                sw.WriteLine();

                for (int i = 0; i < N; i++)
                {
                    sw.Write(x[i].ToString("F4", CultureInfo.InvariantCulture));
                    foreach (var step in saveSteps)
                    {
                        if (snapshots.ContainsKey(step))
                            sw.Write("," + snapshots[step][i].ToString("F6", CultureInfo.InvariantCulture));
                        else
                            sw.Write(",0.0");
                    }

                    sw.WriteLine();
                }
            }
        }
        catch (Exception ex)
        {
            Console.WriteLine($"Ошибка записи файла: {ex.Message}");
        }

        Console.WriteLine("Результаты в heat_variant7.csv");
        Console.WriteLine($"Параметры:\nh = {h}\ndt = {dt}\nN = {N}\nM = {M}");
    }
}