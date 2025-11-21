using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;

namespace ProgrammingAndMathModeling;

public class Lab3
{
    public static double Source(double x) => x * Math.Exp(-2.0 * x);

    public static void Test()
    {
        double L = 1.0;
        double TMAX = 4.0;
        double h = 0.01;
        double dt = 0.0005;

        int N = (int)Math.Round(L / h) + 1;
        h = L / (N - 1);
        int steps = (int)Math.Ceiling(TMAX / dt);
        dt = TMAX / steps;
        double s = (dt * dt) / (h * h);

        Console.WriteLine($"N = {N}, h = {h:F6}, steps = {steps}, dt = {dt:F6}, s = {s:F6}");
        if (dt / h > 1.0)
            Console.WriteLine("ВНИМАНИЕ: dt/h > 1 — схема неустойчива! Уменьшите dt или увеличьте h.");

        double[] x = new double[N];
        double[] S = new double[N];
        for (int i = 0; i < N; i++)
        {
            x[i] = i * h;
            S[i] = Source(x[i]);
        }

        double[] u_prev = new double[N];
        double[] u_curr = new double[N];
        double[] u_next = new double[N];

        for (int i = 0; i < N; i++) u_prev[i] = 0.0;

        for (int i = 1; i < N - 1; i++)
            u_curr[i] = 0.5 * dt * dt * S[i];
        u_curr[0] = 0.0;
        u_curr[N - 1] = 0.0;

        List<int> saveSteps = new List<int>();
        for (int k = 0; k <= 20; k++)
        {
            int idx = (int)Math.Round(k * (double)steps / 20.0);
            if (!saveSteps.Contains(idx)) saveSteps.Add(idx);
        }
        if (!saveSteps.Contains(steps)) saveSteps.Add(steps);

        var snapshots = new Dictionary<int, double[]>();
        snapshots[0] = (double[])u_prev.Clone();
        if (saveSteps.Contains(1)) snapshots[1] = (double[])u_curr.Clone();

        for (int n = 1; n < steps; n++)
        {
            for (int i = 1; i < N - 1; i++)
            {
                u_next[i] = 2.0 * u_curr[i] - u_prev[i]
                            + s * (u_curr[i + 1] - 2.0 * u_curr[i] + u_curr[i - 1])
                            + dt * dt * S[i];
            }

            u_next[0] = 0.0;
            u_next[N - 1] = 0.0;

            int stepIndex = n + 1;
            if (saveSteps.Contains(stepIndex))
                snapshots[stepIndex] = (double[])u_next.Clone();

            Array.Copy(u_curr, u_prev, N);
            Array.Copy(u_next, u_curr, N);
        }

        if (!snapshots.ContainsKey(steps))
            snapshots[steps] = (double[])u_curr.Clone();

        string desktop = Environment.GetFolderPath(Environment.SpecialFolder.DesktopDirectory);
        string filename = Path.Combine(desktop, "wave_variant7.csv");
        using (var sw = new StreamWriter(filename))
        {
            sw.Write("x");
            foreach (int idx in saveSteps)
            {
                double tt = idx * dt;
                sw.Write($",t={tt.ToString("F4", CultureInfo.InvariantCulture)}");
            }
            sw.WriteLine();

            for (int i = 0; i < N; i++)
            {
                sw.Write(x[i].ToString("F6", CultureInfo.InvariantCulture));
                foreach (int idx in saveSteps)
                {
                    if (snapshots.ContainsKey(idx))
                        sw.Write("," + snapshots[idx][i].ToString("F6", CultureInfo.InvariantCulture));
                    else
                        sw.Write(",0.0");
                }
                sw.WriteLine();
            }
        }

        Console.WriteLine($"Готово. CSV сохранён: {filename}");
        Console.WriteLine("Параметры:");
        Console.WriteLine($" h = {h}, dt = {dt}, N = {N}, steps = {steps}, сохранено кадров = {saveSteps.Count}");
    }
}
