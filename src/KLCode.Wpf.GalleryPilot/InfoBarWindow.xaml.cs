using System.Windows;
using System.Windows.Controls;
using ModernWpf.Controls;

namespace KLCode.Wpf.GalleryPilot
{
    public partial class InfoBarWindow : Window
    {
        public InfoBarWindow()
        {
            InitializeComponent();
        }

        private void ShowWarningClick(object sender, RoutedEventArgs e)
        {
            WarningNotice.IsOpen = true;
            WarningNotice.ApplyTemplate();
            if (WarningNotice.Template.FindName("CloseButton", WarningNotice) is Button closeButton)
                closeButton.Focus();
        }

        private void WarningClosed(object sender, InfoBarClosedEventArgs e)
        {
            ShowWarningButton.Focus();
        }

        private void CloseClick(object sender, RoutedEventArgs e)
        {
            Close();
        }
    }
}
