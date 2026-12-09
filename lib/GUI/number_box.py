"""Numeric entry behavior for a WPF TextBox styled with klcNumberBox."""

from math import isinf, isnan


class NumberBox(object):
    def __init__(self, text_box, minimum, maximum, step=1, value=None, suffix=''):
        self._text_box = text_box
        self._minimum, self._maximum, self._step = map(float, (minimum, maximum, step))
        if any(isnan(number) or isinf(number) for number in
               (self._minimum, self._maximum, self._step)):
            raise ValueError('NumberBox bounds and step must be finite.')
        if self._minimum > self._maximum or self._step <= 0:
            raise ValueError('NumberBox requires ordered bounds and a positive step.')
        self._suffix = suffix
        self._value = None
        if value is not None:
            value = float(value)
            if isnan(value) or isinf(value):
                raise ValueError('NumberBox initial value must be finite.')
            self._value = self._clamp(value)
        self._show_value()
        text_box.PreviewKeyDown += self._on_key
        text_box.LostKeyboardFocus += self._on_focus_lost

    @property
    def value(self):
        """The last committed number, or None when the field is empty."""
        return self._value

    def commit(self):
        """Validate the current edit and restore the last value on invalid input."""
        text = self._text_box.Text.strip()
        if not text:
            self._value = None
        else:
            if self._suffix and text.endswith(self._suffix):
                text = text[:-len(self._suffix)].rstrip()
            try:
                value = float(text)
            except ValueError:
                self._show_value()
                return self.value
            if not (isnan(value) or isinf(value)):
                self._value = self._clamp(value)
        self._show_value()
        return self.value

    def step_by(self, steps):
        """Commit the edit, then apply the requested number of steps."""
        if self._text_box.IsReadOnly or not self._text_box.IsEnabled:
            return self.value
        value = self.commit()
        self._value = self._minimum if value is None else self._clamp(value + steps * self._step)
        self._show_value()
        return self.value

    def _clamp(self, value):
        return min(self._maximum, max(self._minimum, value))

    def _show_value(self):
        text = '' if self._value is None else '{:.15g}{}'.format(self._value, self._suffix)
        if self._text_box.Text != text:
            self._text_box.Text = text

    def _on_focus_lost(self, sender, args):
        self.commit()

    def _on_key(self, sender, args):
        from System.Windows.Input import Key, Keyboard, ModifierKeys

        if Keyboard.Modifiers != getattr(ModifierKeys, 'None') or sender.IsReadOnly:
            return
        if args.Key == Key.Enter:
            self.commit()
        elif args.Key == Key.Up:
            self.step_by(1)
        elif args.Key == Key.Down:
            self.step_by(-1)
        else:
            return
        args.Handled = True
