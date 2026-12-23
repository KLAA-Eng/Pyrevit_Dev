# Option 1: ScottPlot 5 Setup Guide
**Unified Architecture for High-Speed Live Telemetry Charts & Coordinate-Locked Free Body Diagrams in Avalonia**

---

## 1. Architecture Overview
Using **ScottPlot 5 (`ScottPlot.Avalonia`)** as a dual-purpose rendering engine lets you build both real-time engineering charts and 2D mechanical Free Body Diagrams (FBDs) on top of hardware-accelerated SkiaSharp canvases. Because ScottPlot operates in real-world engineering units (meters, kilonewtons, seconds) rather than screen pixels, beam geometries and force vectors stay mathematically locked during zooming and panning.

| Feature | Live Telemetry Chart Implementation | Free Body Diagram (FBD) Implementation |
| :--- | :--- | :--- |
| **Primary Plottables** | `DataStreamer`, `Signal`, `Scatter` | `Polygon`, `Line`, `Arrow`, `Text`, `Marker` |
| **Coordinate System** | Time (s) vs. Sensor Value (N, mm, Hz) | Physical Space X (m) vs. Y (m) with 1:1 Square Axis Rule |
| **Update Mechanism** | `DispatcherTimer` calling `AvaPlot.Refresh()` | Mutate vector coordinates in real time + `Refresh()` |

---

## 2. NuGet Package Installation
Install the official Avalonia package via CLI or your IDE's NuGet Package Manager (compatible with Avalonia 11+):

```bash
dotnet add package ScottPlot.Avalonia
```

---

## 3. XAML UserControl Setup
Create a reusable view containing stacked `AvaPlot` controls—one configured for the FBD viewport and another for live sensor or simulation telemetry.

```xml
<UserControl xmlns="https://github.com/avaloniaui"
             xmlns:x="http://schemas.microsoft.com/winfx/2006/xaml"
             xmlns:sp="clr-namespace:ScottPlot.Avalonia;assembly=ScottPlot.Avalonia"
             x:Class="EngineeringApp.Views.FbdSimulationView">
    <Grid RowDefinitions="2*, 1*" Margin="10">
        <!-- Top: Free Body Diagram Viewport -->
        <Border Grid.Row="0" BorderBrush="#CBD5E1" BorderThickness="1" CornerRadius="4" Margin="0,0,0,8">
            <sp:AvaPlot x:Name="FbdPlot" />
        </Border>

        <!-- Bottom: Live Reaction Force Telemetry -->
        <Border Grid.Row="1" BorderBrush="#CBD5E1" BorderThickness="1" CornerRadius="4">
            <sp:AvaPlot x:Name="TelemetryPlot" />
        </Border>
    </Grid>
</UserControl>
```

---

## 4. C# Implementation: Free Body Diagram & Live Loop
The code-behind below demonstrates rendering a 4-meter simply supported beam with pinned/roller supports, a dynamic point load, reaction vectors, and a live 30 Hz telemetry stream.

```csharp
using System;
using Avalonia.Controls;
using Avalonia.Threading;
using ScottPlot;
using ScottPlot.Plottables;

namespace EngineeringApp.Views;

public partial class FbdSimulationView : UserControl
{
    private readonly DispatcherTimer _simTimer;
    private DataStreamer _reactionStreamer = null!;
    private Arrow _appliedLoadArrow = null!;
    private Arrow _reactionLeftArrow = null!;
    private Arrow _reactionRightArrow = null!;
    private Text _loadLabel = null!;
    private double _time = 0;

    public FbdSimulationView()
    {
        InitializeComponent();
        SetupFbdCanvas();
        SetupLiveChart();

        // 30 Hz simulation & UI refresh loop
        _simTimer = new DispatcherTimer { Interval = TimeSpan.FromMilliseconds(33) };
        _simTimer.Tick += OnSimulationTick;
        _simTimer.Start();
    }

    private void SetupFbdCanvas()
    {
        var plot = FbdPlot.Plot;
        plot.Title("Simply Supported Beam - Free Body Diagram (Units: m, kN)");
        plot.Axes.SquareUnits(); // Locks 1:1 aspect ratio so angles/geometry don't distort

        // 1. Draw Rigid Beam Body (0m to 4m, thickness 0.2m)
        Coordinates[] beamCorners = {
            new(0, -0.1), new(4, -0.1), new(4, 0.1), new(0, 0.1)
        };
        var beam = plot.Add.Polygon(beamCorners);
        beam.FillColor = Colors.LightSteelBlue;
        beam.LineColor = Colors.SlateGray;
        beam.LineWidth = 2;

        // 2. Draw Pin Support at x=0 and Roller at x=4
        plot.Add.Marker(0, -0.15, MarkerShape.FilledTriangleUp, size: 14, color: Colors.DarkSlateGray);
        plot.Add.Marker(4, -0.15, MarkerShape.FilledCircle, size: 12, color: Colors.DarkSlateGray);

        // 3. Add Force Vectors (Base -> Tip in coordinate space)
        _appliedLoadArrow = plot.Add.Arrow(new Coordinates(2.0, 1.5), new Coordinates(2.0, 0.1));
        _appliedLoadArrow.ArrowFillColor = Colors.Crimson;
        _appliedLoadArrow.ArrowLineWidth = 0;
        _appliedLoadArrow.ArrowWidth = 6;
        _appliedLoadArrow.ArrowheadWidth = 16;

        _reactionLeftArrow = plot.Add.Arrow(new Coordinates(0.0, -1.0), new Coordinates(0.0, -0.2));
        _reactionLeftArrow.ArrowFillColor = Colors.SeaGreen;
        _reactionLeftArrow.ArrowLineWidth = 0;

        _reactionRightArrow = plot.Add.Arrow(new Coordinates(4.0, -1.0), new Coordinates(4.0, -0.2));
        _reactionRightArrow.ArrowFillColor = Colors.SeaGreen;
        _reactionRightArrow.ArrowLineWidth = 0;

        _loadLabel = plot.Add.Text("F = 10.0 kN", 2.1, 1.3);
        _loadLabel.LabelFontColor = Colors.Crimson;
        _loadLabel.LabelBold = true;

        plot.Axes.SetLimits(-0.8, 4.8, -1.8, 2.2);
        FbdPlot.Refresh();
    }

    private void SetupLiveChart()
    {
        var plot = TelemetryPlot.Plot;
        plot.Title("Left Support Reaction Force R_A (kN)");
        _reactionStreamer = plot.Add.DataStreamer(300); // Rolling 300-sample window
        _reactionStreamer.ViewScrollLeft();
        _reactionStreamer.LineColor = Colors.SeaGreen;
        _reactionStreamer.LineWidth = 2;
        plot.Axes.SetLimitsY(0, 15);
    }

    private void OnSimulationTick(object? sender, EventArgs e)
    {
        _time += 0.033;
        double beamLength = 4.0;
        double loadX = 2.0 + 1.5 * Math.Sin(_time * 1.5);
        double forceMag = 10.0;

        // Static equilibrium: R_B = F * (x / L), R_A = F - R_B
        double rB = forceMag * (loadX / beamLength);
        double rA = forceMag - rB;

        // Update FBD Arrow Positions & Lengths proportionally
        _appliedLoadArrow.Base = new Coordinates(loadX, 1.5);
        _appliedLoadArrow.Tip = new Coordinates(loadX, 0.1);
        _loadLabel.Location = new Coordinates(loadX + 0.12, 1.3);

        _reactionLeftArrow.Base = new Coordinates(0, -0.2 - (rA * 0.12));
        _reactionRightArrow.Base = new Coordinates(4, -0.2 - (rB * 0.12));

        _reactionStreamer.Add(rA);
        FbdPlot.Refresh();
        TelemetryPlot.Refresh();
    }
}
```

---

> **Engineering Tip — Curved Moment Arrows & Distributed Loads:**  
> ScottPlot does not include a built-in curved arc arrow, but you can generate one in 6 lines of C# by computing 20 points along a circle radius `(x + r*cos(theta), y + r*sin(theta))` using `plot.Add.ScatterLine()` and placing a small `plot.Add.Arrow()` tangent to the final two points. For distributed loads, render a translucent `Polygon` bounded by a loop of downward `Arrow` plottables.
