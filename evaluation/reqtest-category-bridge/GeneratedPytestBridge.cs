using System.Diagnostics;
using Supermarket.API;

namespace ReqTestCategoryBridge;

public sealed class GeneratedPytestBridge
{
    [Fact]
    public async Task GeneratedPythonTestRunsAgainstApi()
    {
        const string serviceUrl = "http://127.0.0.1:5277";
        var testFile = Environment.GetEnvironmentVariable("REQTEST_TEST_FILE")
            ?? throw new InvalidOperationException("REQTEST_TEST_FILE is required");
        var python = Environment.GetEnvironmentVariable("REQTEST_PYTHON") ?? "python";
        var host = Program.CreateHostBuilder(new[] { "--urls", serviceUrl }).Build();
        await host.StartAsync();
        try
        {
            var start = new ProcessStartInfo(python)
            {
                RedirectStandardOutput = true,
                RedirectStandardError = true,
                UseShellExecute = false,
                WorkingDirectory = Path.GetDirectoryName(testFile)!
            };
            start.Environment.Remove("GROQ_API_KEY");
            start.Environment.Remove("OPENAI_API_KEY");
            start.Environment.Remove("REQTEST_API_KEY");
            start.ArgumentList.Add("-m");
            start.ArgumentList.Add("pytest");
            start.ArgumentList.Add(testFile);
            start.ArgumentList.Add("-q");
            start.ArgumentList.Add("--tb=short");
            start.Environment["REQTEST_API_BASE_URL"] = serviceUrl;
            using var process = Process.Start(start)
                ?? throw new InvalidOperationException("Could not launch pytest");
            var stdout = process.StandardOutput.ReadToEndAsync();
            var stderr = process.StandardError.ReadToEndAsync();
            await process.WaitForExitAsync();
            var output = (await stdout) + "\n" + (await stderr);
            Assert.True(process.ExitCode == 0, $"pytest exit={process.ExitCode}\n{output}");
        }
        finally
        {
            await host.StopAsync();
            host.Dispose();
        }
    }
}
