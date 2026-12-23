# Option 2: Avalonia Canvas + PanAndZoom Setup Guide
**Interactive MVVM Vector Editor for Custom Free Body Diagrams Paired with LiveCharts2**

---

## 1. Architecture Overview
If engineers or students need to **click, drag, snap, or rotate force vectors** directly on custom CAD geometries, native Avalonia vector graphics inside a `ZoomBorder` (from **wieslawsoltes/PanAndZoom**) provide full XAML styling and native pointer hit-testing. Pair this interactive canvas with **LiveCharts2** or **ScottPlot** in an adjacent panel for live telemetry.

| Layer | Recommended Library / Control | Responsibility |
| :--- | :--- | :--- |
| **Viewport Navigation** | `PanAndZoom` (`ZoomBorder`) | Smooth zoom-to-cursor, middle-click pan, fit-to-screen |
| **FBD Surface & Vectors** | Avalonia `Canvas` + `ItemsControl` | MVVM-bound rigid body shapes, draggable force arrows, moment arcs |
| **Live Telemetry Charts** | `LiveChartsCore.SkiaSharpView.Avalonia` | Reactive `ObservableCollection` charts synced to FBD solver |

---

## 2. NuGet Package Installation
Install `PanAndZoom` for the interactive CAD viewport and `LiveChartsCore.SkiaSharpView.Avalonia` (or `ScottPlot.Avalonia`) for charts:

```bash
dotnet add package PanAndZoom
dotnet add package LiveChartsCore.SkiaSharpView.Avalonia --prerelease
```

---

## 3. ViewModel & Vector Data Model
Represent each force vector as an observable model with application coordinates `(X, Y)`, magnitude, and angle in degrees. Because Avalonia's screen Y-axis points downward, negate Y or apply a `ScaleTransform(1, -1)` on the engineering canvas.

```csharp
using System.Collections.ObjectModel;
using System.ComponentModel;
using System.Runtime.CompilerServices;

namespace EngineeringApp.ViewModels;

public class ForceVectorViewModel : INotifyPropertyChanged
{
    private double _x;
    private double _y;
    private double _magnitude;
    private double _angleDegrees;

    public string Name { get; set; } = "F1";

    public double X { get => _x; set { _x = value; OnPropertyChanged(); } }
    public double Y { get => _y; set { _y = value; OnPropertyChanged(); } }
    public double Magnitude { get => _magnitude; set { _magnitude = value; OnPropertyChanged(); OnPropertyChanged(nameof(ArrowLength)); OnPropertyChanged(nameof(Label)); } }
    public double AngleDegrees { get => _angleDegrees; set { _angleDegrees = value; OnPropertyChanged(); } }

    // Scale visual pixel length proportionally to force magnitude
    public double ArrowLength => 40.0 + (Magnitude * 4.0);
    public string Label => $"{Name}: {Magnitude:F1} kN @ {AngleDegrees:F0}°";

    public event PropertyChangedEventHandler? PropertyChanged;
    protected void OnPropertyChanged([CallerMemberName] string? name = null)
        => PropertyChanged?.Invoke(this, new PropertyChangedEventArgs(name));
}

public class FbdEditorViewModel
{
    public ObservableCollection<ForceVectorViewModel> Forces { get; } = new()
    {
        new ForceVectorViewModel { Name = "P1", X = 250, Y = 200, Magnitude = 15.0, AngleDegrees = 90 },
        new ForceVectorViewModel { Name = "P2", X = 450, Y = 200, Magnitude = 22.5, AngleDegrees = 135 }
    };
}
```

---

## 4. XAML Setup: ZoomBorder + Draggable Force Vector Template
Wrap a fixed-size engineering `Canvas` inside `paz:ZoomBorder`. Each force vector is rendered via an `ItemsControl` whose `DataTemplate` draws a vector arrow path rotated around its point of application `(0,0)`.

```xml
<UserControl xmlns="https://github.com/avaloniaui"
             xmlns:x="http://schemas.microsoft.com/winfx/2006/xaml"
             xmlns:paz="using:Avalonia.Controls.PanAndZoom"
             xmlns:vm="using:EngineeringApp.ViewModels"
             x:Class="EngineeringApp.Views.InteractiveFbdView"
             x:DataType="vm:FbdEditorViewModel">

    <paz:ZoomBorder x:Name="ZoomBorder" Stretch="None" ZoomSpeed="1.2"
                    PanButton="Middle" Background="#F8FAFC" ClipToBounds="True">
        <Canvas Width="800" Height="500" Background="White">
            <!-- Rigid Body Geometry (Beam) -->
            <Rectangle Canvas.Left="150" Canvas.Top="200" Width="500" Height="24"
                       Fill="#CBD5E1" Stroke="#334155" StrokeThickness="2" />

            <!-- Dynamic MVVM Force Vectors -->
            <ItemsControl ItemsSource="{Binding Forces}">
                <ItemsControl.ItemsPanel>
                    <ItemsPanelTemplate>
                        <Canvas />
                    </ItemsPanelTemplate>
                </ItemsControl.ItemsPanel>

                <ItemsControl.ItemContainerTheme>
                    <ControlTheme TargetType="ContentPresenter" x:DataType="vm:ForceVectorViewModel">
                        <Setter Property="Canvas.Left" Value="{Binding X}" />
                        <Setter Property="Canvas.Top" Value="{Binding Y}" />
                    </ControlTheme>
                </ItemsControl.ItemContainerTheme>

                <ItemsControl.ItemTemplate>
                    <DataTemplate x:DataType="vm:ForceVectorViewModel">
                        <Grid Cursor="Hand" PointerPressed="OnForcePointerPressed"
                              PointerMoved="OnForcePointerMoved" PointerReleased="OnForcePointerReleased">
                            <Grid.RenderTransform>
                                <RotateTransform Angle="{Binding AngleDegrees}" />
                            </Grid.RenderTransform>

                            <!-- Arrow Shaft + Head pointing into (0,0) application point -->
                            <StackPanel Orientation="Horizontal" Margin="0,-8,0,0">
                                <Polygon Points="0,8 14,0 14,16" Fill="#DC2626" />
                                <Rectangle Width="{Binding ArrowLength}" Height="4" Fill="#DC2626" VerticalAlignment="Center" />
                                <TextBlock Text="{Binding Label}" Foreground="#DC2626" FontWeight="Bold" Margin="6,0,0,0" />
                            </StackPanel>
                        </Grid>
                    </DataTemplate>
                </ItemsControl.ItemTemplate>
            </ItemsControl>
        </Canvas>
    </paz:ZoomBorder>
</UserControl>
```

---

## 5. Code-Behind Pointer Dragging Logic
Because the `Canvas` sits inside a `ZoomBorder`, calling `e.GetPosition(parentCanvas)` automatically accounts for current pan and zoom transformations.

```csharp
using Avalonia;
using Avalonia.Controls;
using Avalonia.Input;
using EngineeringApp.ViewModels;

namespace EngineeringApp.Views;

public partial class InteractiveFbdView : UserControl
{
    private ForceVectorViewModel? _draggedForce;

    public InteractiveFbdView() => InitializeComponent();

    private void OnForcePointerPressed(object? sender, PointerPressedEventArgs e)
    {
        if (sender is Control { DataContext: ForceVectorViewModel vm } && e.GetCurrentPoint(this).Properties.IsLeftButtonPressed)
        {
            _draggedForce = vm;
            e.Pointer.Capture((IInputElement)sender);
            e.Handled = true;
        }
    }

    private void OnForcePointerMoved(object? sender, PointerEventArgs e)
    {
        if (_draggedForce is null || sender is not Control control) return;
        if (control.Parent?.Parent is Canvas canvas)
        {
            Point pos = e.GetPosition(canvas);
            // Snap X along the beam (150 to 650) in 10px increments
            _draggedForce.X = System.Math.Clamp(System.Math.Round(pos.X / 10.0) * 10.0, 150, 650);
        }
    }

    private void OnForcePointerReleased(object? sender, PointerReleasedEventArgs e)
    {
        _draggedForce = null;
        e.Pointer.Capture(null);
    }
}
```

---

> **Engineering Tip — Curved Moment Arrows in XAML:**  
> Use Avalonia's native `<Arc StartAngle="30" SweepAngle="260" Width="40" Height="40" Stroke="#2563EB" StrokeThickness="3" />` paired with a small triangular `Polygon` at the arc endpoint to represent bending moments (Mz) cleanly in MVVM.
