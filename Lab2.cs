using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;

namespace ProgrammingAndMathModeling;

public class Lab2
{
    static double Source(double x)
    {
        if (x >= 0.4 && x <= 0.6) return 100.0 * (x - 0.4) * (0.6 - x);
        return 0.0;
    }

    static double[] SolveTridiagonal(double[] a, double[] b, double[] c, double[] d)
    {
        int n = d.Length;
        double[] A = new double[n];
        double[] B = new double[n];
        double[] x = new double[n];

        A[0] = c[0] / b[0];
        B[0] = d[0] / b[0];
        for (int i = 1; i < n; i++)
        {
            double divider = b[i] - a[i] * A[i - 1];
            if (Math.Abs(divider) < 1e-15) divider = 1e-15;
            A[i] = (i == n - 1) ? 0.0 : c[i] / divider;
            B[i] = (d[i] - a[i] * B[i - 1]) / divider;
        }

        x[n - 1] = B[n - 1];
        for (int i = n - 2; i >= 0; i--)
            x[i] = B[i] - A[i] * x[i + 1];

        return x;
    }

    public static void Test()
    {
        double L = 1.0;
        double Tmax = 4.0;
        double h = 0.01;
        double dt = 0.0005;


        int steps = (int)Math.Ceiling(Tmax / dt);
        int M = steps + 1;
        int N = (int)Math.Round(L / h) + 1;
        h = L / (N - 1);

        Console.WriteLine($"Grid: N={N} points, steps={steps}, h={h}, dt={dt}");

        double[] x = new double[N];
        double[] f = new double[N];
        for (int i = 0; i < N; i++)
        {
            x[i] = i * h;
            f[i] = Source(x[i]);
        }

        double r = dt / (h * h);

        double[] Tprev = new double[N];
        for (int i = 0; i < N; i++) Tprev[i] = 0.0;

        List<int> saveSteps = new List<int>();
        for (int k = 0; k <= 10; k++)
        {
            int idx = (int)Math.Round(k * (double)steps / 10.0);
            if (!saveSteps.Contains(idx)) saveSteps.Add(idx);
        }

        var snapshots = new Dictionary<int, double[]>();
        snapshots[0] = (double[])Tprev.Clone();

        // arrays for tridiagonal system
        double[] a = new double[N];
        double[] b = new double[N];
        double[] c = new double[N];
        double[] d = new double[N];

        for (int n = 0; n < steps; n++)
        {
            a[0] = 0.0;
            b[0] = 1.0 + r;
            c[0] = -r;
            d[0] = (1.0 - r) * Tprev[0] + r * Tprev[1] + dt * f[0];

            for (int i = 1; i <= N - 2; i++)
            {
                a[i] = -r / 2.0;
                b[i] = 1.0 + r;
                c[i] = -r / 2.0;
                d[i] = (1.0 - r) * Tprev[i] + (r / 2.0) * (Tprev[i - 1] + Tprev[i + 1]) + dt * f[i];
            }

            a[N - 1] = -r;
            b[N - 1] = 1.0 + r;
            c[N - 1] = 0.0;
            d[N - 1] = r * Tprev[N - 2] + (1.0 - r) * Tprev[N - 1] + dt * f[N - 1];

            double[] Tnext = SolveTridiagonal(a, b, c, d);

            int stepIndex = n + 1;
            if (saveSteps.Contains(stepIndex))
                snapshots[stepIndex] = (double[])Tnext.Clone();

            Tprev = Tnext;
        }

        if (!snapshots.ContainsKey(steps))
            snapshots[steps] = (double[])Tprev.Clone();

        string filePath = "heat_variant7.csv";
        using (var sw = new StreamWriter(filePath))
        {
            // header: x, t=...
            sw.Write("x");
            foreach (int idx in saveSteps)
            {
                double tt = idx * dt;
                sw.Write($",t={tt.ToString("F4", CultureInfo.InvariantCulture)}");
            }
            if (!saveSteps.Contains(steps))
            {
                double tt = steps * dt;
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
                if (!saveSteps.Contains(steps))
                    sw.Write("," + snapshots[steps][i].ToString("F6", CultureInfo.InvariantCulture));
                sw.WriteLine();
            }
        }

        Console.WriteLine($"CSV saved to: {filePath}");
        double avg = 0.0;
        var final = snapshots[steps];
        for (int i = 0; i < N; i++) avg += final[i];
        avg /= N;
        double integralF = 0.0;
        for (int i = 0; i < N; i++)
        {
            double w = 1.0;
            if (i == 0 || i == N - 1) w = 0.5;
            integralF += w * f[i];
        }
        integralF *= h;
        Console.WriteLine($"Final avg(T) ~ {avg:F6}");
        Console.WriteLine($"Integral of f (approx) = {integralF:F6}, expected avg growth ≈ integralF * t = {integralF * (steps * dt):F6}");
        Console.WriteLine("Done.");
    }
}
