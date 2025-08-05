import tkinter as tk
from tkinter import ttk


class IntegerSpinbox(ttk.Frame):
    """A validated spinbox for integer values with range enforcement.

    Args:
        parent: Parent widget
        prefix: Text to display before the spinbox
        from_: Minimum allowed value
        to: Maximum allowed value
        textvariable: Optional StringVar to link with the spinbox
        increment: Step size for value changes
        default: Initial value
    """

    def __init__(
            self,
            parent,
            prefix: str = '',
            min_value: int = 0,
            max_value: int = 100,
            textvariable: tk.StringVar = None,
            increment: int = 1,
            default: int = 1
    ):
        super().__init__(parent)
        self._prefix = prefix
        self._min_value = min_value
        self._max_value = max_value
        self._increment = increment

        # Validate range
        if min_value > max_value:
            raise ValueError(f'{min_value} value cannot be greater than {max_value} value')

        if textvariable is None:
            textvariable = tk.StringVar()

        self._setup_ui(default, textvariable)
        self._bind_events()

    def _setup_ui(self, default: int, textvariable: tk.StringVar) -> None:
        """Initialize the spinbox UI components."""
        self.label_prefix = ttk.Label(self, text=self._prefix)
        self.spinbox = ttk.Spinbox(
            self,
            from_=self._min_value,
            to=self._max_value,
            textvariable=textvariable,
            text=default,
            increment=self._increment,
            validate='key',
            validatecommand=(self.register(self._validate_int), '%P')
        )

        # Ensure default is within bounds
        clamped_default = max(self._min_value, min(self._max_value, default))
        self.spinbox.set(clamped_default)

        self.label_prefix.pack(side='left')
        self.spinbox.pack(side='left', padx=10)

    def _bind_events(self) -> None:
        """Bind keyboard and focus events for value adjustment."""
        self.spinbox.bind('<FocusOut>', self._enforce_range)

        key_bindings = {
            '<Up>': self._increment,
            '<Down>': -self._increment,
            '<Prior>': self._increment * 10,  # Page Up
            '<Next>': -self._increment * 10  # Page Down
        }

        for key, delta in key_bindings.items():
            self.spinbox.bind(key, lambda e, d=delta: self._adjust_value(d))

    def _select_all_text(self, event: tk.Event) -> None:
        """Select all text when spinbox gets focus."""
        self.spinbox.selection_range(0, tk.END)

    def _adjust_value(self, delta: int) -> None:
        """Adjust the current value by delta, clamping within range."""
        try:
            current = int(self.spinbox.get())
            new_value = max(self._min_value, min(self._max_value, current + delta))
            self.spinbox.set(new_value)
        except ValueError:
            self.spinbox.set(self._min_value)
        return 'break'  # Prevent default behavior

    def _validate_int(self, new_value: str) -> bool:
        """Validate that the input is an integer within allowed range."""
        if not new_value:  # Allow empty field (will be clamped on focus out)
            return True

        if new_value == '-':  # Allow minus sign for negative numbers
            return self._min_value < 0

        if not new_value.lstrip('-').isdigit():
            return False

        # Check range if we have a complete number
        if new_value[-1].isdigit():
            try:
                value = int(new_value)
                return self._min_value <= value <= self._max_value
            except ValueError:
                return False
        return True

    def _enforce_range(self, event: tk.Event) -> None:
        """Clamp the value to the valid range on focus loss."""
        try:
            value = int(self.spinbox.get())
            clamped_value = max(self._min_value, min(self._max_value, value))
            if value != clamped_value:
                self.spinbox.set(clamped_value)
        except ValueError:
            self.spinbox.set(self._min_value)

    def get(self) -> int:
        """Return the current integer value of the spinbox."""
        try:
            return int(self.spinbox.get())
        except ValueError:
            return self._min_value
