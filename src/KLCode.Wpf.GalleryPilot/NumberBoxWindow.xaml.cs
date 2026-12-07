using System.Globalization;
using System.Windows;
using ModernWpf.Controls;

namespace KLCode.Wpf.GalleryPilot
{
    public partial class NumberBoxWindow : Window
    {
        private static readonly PreviewScaleFormatter ScaleFormatter = new PreviewScaleFormatter();

        public NumberBoxWindow()
        {
            InitializeComponent();
            Scale.NumberFormatter = ScaleFormatter;
            Scale.ValueChanged += (sender, args) => UpdateCommittedValue();
            UpdateCommittedValue();
        }

        private void UpdateCommittedValue()
        {
            CommittedValue.Text = double.IsNaN(Scale.Value) ? "No value" : ScaleFormatter.FormatDouble(Scale.Value);
        }

        private void CloseClick(object sender, RoutedEventArgs e)
        {
            Close();
        }

        private sealed class PreviewScaleFormatter : INumberBoxNumberFormatter
        {
            public string FormatDouble(double value)
            {
                return value.ToString("0.########", CultureInfo.CurrentCulture) + "%";
            }

            public double? ParseDouble(string text)
            {
                text = text.Trim();
                if (text.EndsWith("%", System.StringComparison.Ordinal))
                    text = text.Substring(0, text.Length - 1);

                if (double.TryParse(text, NumberStyles.Float, CultureInfo.CurrentCulture, out double value) &&
                    !double.IsNaN(value) && !double.IsInfinity(value))
                    return value;

                return null;
            }
        }
    }
}
