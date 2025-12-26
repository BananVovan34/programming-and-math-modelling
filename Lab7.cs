using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;

namespace ProgrammingAndMathModeling;

public class Lab7
{
    static double Source(double x)
    {
        if (x >= 0.4 && x <= 0.6)
            return 100.0 * (x - 0.4) * (0.6 - x);
        return 0.0;
    }

    static double Kappa(double T)
    {
        double k0 = 1.0;
        double beta = 1.0;
        return k0 * Math.Pow(Math.Max(T, 1e-8), beta);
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
        double[] Tcurr = new double[N];

        for (int i = 0; i < N; i++)
            Tprev[i] = 0.0;

        int newtonIters = 5;

        List<int> saveSteps = new();
        for (int k = 0; k <= 10; k++)
            saveSteps.Add(k * (M - 1) / 10);

        Dictionary<int, double[]> snapshots = new();

        for (int n = 0; n < M - 1; n++)
        {
            Array.Copy(Tprev, Tcurr, N);

            for (int iter = 0; iter < newtonIters; iter++)
            {
                double[] A = new double[N];
                double[] B = new double[N];
                double[] C = new double[N];
                double[] D = new double[N];

                for (int i = 1; i < N - 1; i++)
                {
                    double kp = Kappa(0.5 * (Tcurr[i] + Tcurr[i + 1]));
                    double km = Kappa(0.5 * (Tcurr[i] + Tcurr[i - 1]));

                    A[i] = -dt * km / (h * h);
                    C[i] = -dt * kp / (h * h);
                    B[i] = 1.0 - A[i] - C[i];

                    double flux =
                        (kp * (Tcurr[i + 1] - Tcurr[i]) -
                         km * (Tcurr[i] - Tcurr[i - 1])) / (h * h);

                    D[i] = Tprev[i] + dt * (flux + Source(x[i]));
                }

                B[0] = 1.0;
                C[0] = -1.0;
                D[0] = 0.0;

                A[N - 1] = -1.0;
                B[N - 1] = 1.0;
                D[N - 1] = 0.0;

                double[] alpha = new double[N];
                double[] beta = new double[N];

                alpha[0] = -C[0] / B[0];
                beta[0] = D[0] / B[0];

                for (int i = 1; i < N; i++)
                {
                    double denom = B[i] + A[i] * alpha[i - 1];
                    alpha[i] = -C[i] / denom;
                    beta[i] = (D[i] - A[i] * beta[i - 1]) / denom;
                }

                Tcurr[N - 1] = beta[N - 1];
                for (int i = N - 2; i >= 0; i--)
                    Tcurr[i] = alpha[i] * Tcurr[i + 1] + beta[i];
            }

            if (saveSteps.Contains(n))
                snapshots[n] = (double[])Tcurr.Clone();

            Array.Copy(Tcurr, Tprev, N);
        }

        snapshots[M - 1] = (double[])Tprev.Clone();

        try
        {
            using StreamWriter sw = new("heat_nonlinear__variant7.csv");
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
            Console.WriteLine(Directory.GetCurrentDirectory());
            Console.WriteLine("Лаба 7 (неявная схема) готова.");
            Console.WriteLine("Файл: heat_nonlinear_implicit_variant7.csv");
        }
        catch (Exception ex)
        {
            Console.WriteLine("Ошибка записи файла:");
            Console.WriteLine(ex.Message);
        }
    }
}
