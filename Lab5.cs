using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;

namespace ProgrammingAndMathModeling;

public class Lab5
{
    public static double Source(double x)
    {
        if (x >= 0.4 && x <= 0.6)
            return 100.0 * (x - 0.4) * (0.6 - x);
        return 0.0;
    }

    static double Kappa(double T)
    {
        double k0 = 1.0;
        double beta = 1.0;
        return k0 * Math.Pow(Math.Max(T, 0.0), beta);
    }

    public static void Test()
    {
        double L = 1.0;
        double Tmax = 4.0;

        double h = 0.01;
        double dt = 1e-5;

        int N = (int)(L / h) + 1;
        int M = (int)(Tmax / dt) + 1;

        double[] x = new double[N];
        for (int i = 0; i < N; i++)
            x[i] = i * h;

        double[] Tprev = new double[N];
        double[] Tnext = new double[N];

        for (int i = 0; i < N; i++)
            Tprev[i] = 0.0;

        List<int> saveSteps = new();
        for (int k = 0; k <= 10; k++)
            saveSteps.Add(k * (M - 1) / 10);

        Dictionary<int, double[]> snapshots = new();

        for (int n = 0; n < M - 1; n++)
        {
            for (int i = 1; i < N - 1; i++)
            {
                double kPlus = Kappa(0.5 * (Tprev[i] + Tprev[i + 1]));
                double kMinus = Kappa(0.5 * (Tprev[i] + Tprev[i - 1]));

                double flux =
                    (kPlus * (Tprev[i + 1] - Tprev[i]) -
                     kMinus * (Tprev[i] - Tprev[i - 1])) / (h * h);

                Tnext[i] = Tprev[i] + dt * (flux + Source(x[i]));
            }

            Tnext[0] = Tnext[1];
            Tnext[N - 1] = Tnext[N - 2];

            if (saveSteps.Contains(n))
                snapshots[n] = (double[])Tprev.Clone();

            Array.Copy(Tnext, Tprev, N);
        }

        snapshots[M - 1] = (double[])Tprev.Clone();

        using StreamWriter sw = new("heat_nonlinear_variant7.csv");
        sw.Write("x");
        foreach (var step in saveSteps)
            sw.Write($",t={step * dt:F4}");
        sw.WriteLine();

        for (int i = 0; i < N; i++)
        {
            sw.Write(x[i].ToString("F4", CultureInfo.InvariantCulture));
            foreach (var step in saveSteps)
                sw.Write("," + snapshots[step][i].ToString("F6", CultureInfo.InvariantCulture));
            sw.WriteLine();
        }
    }
}
