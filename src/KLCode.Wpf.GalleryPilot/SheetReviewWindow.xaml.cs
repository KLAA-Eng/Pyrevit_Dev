using System.Windows;

namespace KLCode.Wpf.GalleryPilot
{
    public partial class SheetReviewWindow : Window
    {
        public SheetReviewWindow()
        {
            InitializeComponent();
            SheetsList.ItemsSource = new[]
            {
                new SheetSample("S001", "General Notes", "For coordination"),
                new SheetSample("S101", "Foundation Plan", "For review"),
                new SheetSample("S201", "Level 2 Framing Plan", "For coordination"),
                new SheetSample("S501", "Typical Steel Details", "For review")
            };
        }

        private void CloseClick(object sender, RoutedEventArgs e)
        {
            Close();
        }

        private sealed class SheetSample
        {
            public SheetSample(string number, string title, string status)
            {
                Number = number;
                Title = title;
                Status = status;
            }

            public string Number { get; }
            public string Title { get; }
            public string Status { get; }
        }
    }
}
