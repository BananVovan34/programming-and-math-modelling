using System;
using System.Globalization;
using System.IO;

namespace ProgrammingAndMathModeling;

public class Lab6
{
    static double a = 1.0;
    static double b = 2.0;

    static double Rho(double x, double y)
    {
        return (x - y) * (x - y);
    }

    static double Left(double y) => Math.Pow(Math.Sin(Math.PI * y), 2);
    static double Right(double y) => Math.Exp(Math.Sin(Math.PI * y)) - 1.0;
    static double Bottom(double x) => x * (1.0 - x);
    static double Top(double x) => x * (1.0 - x) * Math.Exp(x);

    public static void Test()
    {
        int Nx = 50;
        int Ny = 100;

        double hx = a / Nx;
        double hy = b / Ny;

        double tau = 0.2 * Math.Min(hx * hx, hy * hy);

        double[,] u = new double[Nx + 1, Ny + 1];
        double[,] uNew = new double[Nx + 1, Ny + 1];

        // Начальное приближение
        for (int i = 0; i <= Nx; i++)
            for (int j = 0; j <= Ny; j++)
                u[i, j] = 0.0;

        int maxIter = 20000;
        double eps = 1e-6;

        for (int iter = 0; iter < maxIter; iter++)
        {
            double maxDiff = 0.0;

            for (int j = 0; j <= Ny; j++)
            {
                double y = j * hy;
                u[0, j] = Left(y);
                u[Nx, j] = Right(y);
            }

            for (int i = 0; i <= Nx; i++)
            {
                double x = i * hx;
                u[i, 0] = Bottom(x);
                u[i, Ny] = Top(x);
            }

            for (int i = 1; i < Nx; i++)
            {
                double x = i * hx;
                for (int j = 1; j < Ny; j++)
                {
                    double y = j * hy;

                    uNew[i, j] =
                        u[i, j] +
                        tau * (
                            (u[i + 1, j] - 2 * u[i, j] + u[i - 1, j]) / (hx * hx) +
                            (u[i, j + 1] - 2 * u[i, j] + u[i, j - 1]) / (hy * hy) -
                            Rho(x, y)
                        );

                    maxDiff = Math.Max(maxDiff, Math.Abs(uNew[i, j] - u[i, j]));
                }
            }

            for (int i = 1; i < Nx; i++)
                for (int j = 1; j < Ny; j++)
                    u[i, j] = uNew[i, j];

            if (maxDiff < eps)
            {
                Console.WriteLine($"Сходимость достигнута за {iter} итераций");
                break;
            }
        }

        using StreamWriter sw = new("poisson_variant7.csv");
        sw.WriteLine("x,y,u");

        for (int i = 0; i <= Nx; i++)
        {
            double x = i * hx;
            for (int j = 0; j <= Ny; j++)
            {
                double y = j * hy;
                sw.WriteLine(
                    $"{x.ToString("F5", CultureInfo.InvariantCulture)}," +
                    $"{y.ToString("F5", CultureInfo.InvariantCulture)}," +
                    $"{u[i, j].ToString("F6", CultureInfo.InvariantCulture)}"
                );
            }
        }
    }
}
