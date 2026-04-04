import customtkinter as ctk
import threading
from tkinter import messagebox
from bot.client import get_binance_client
from bot.validators import validate_inputs
from bot.orders import execute_order

# System Design: Modern UI Theming
ctk.set_appearance_mode("System")  # Uses your OS Dark/Light mode
ctk.set_default_color_theme("blue")

class AdvancedTradingTerminal(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Primetrade.ai - Pro Terminal")
        self.geometry("450x650")
        self.grid_columnconfigure(0, weight=1)

        # Header
        self.header = ctk.CTkLabel(self, text="Futures Order Panel", font=ctk.CTkFont(size=20, weight="bold"))
        self.header.grid(row=0, column=0, pady=(20, 10))

        # Main Input Frame
        self.frame = ctk.CTkFrame(self)
        self.frame.grid(row=1, column=0, padx=20, pady=10, sticky="nsew")
        self.frame.grid_columnconfigure(1, weight=1)

        # Inputs
        self._build_input_row("Symbol:", 0, "BTCUSDT", is_combo=False)
        self.symbol_var = self._last_var

        self._build_input_row("Side:", 1, ["BUY", "SELL"], is_combo=True)
        self.side_var = self._last_var

        self._build_input_row("Type:", 2, ["MARKET", "LIMIT", "STOP_MARKET"], is_combo=True, command=self.toggle_price_fields)
        self.type_var = self._last_var

        self._build_input_row("Quantity:", 3, "0.01", is_combo=False)
        self.qty_var = self._last_var

        self._build_input_row("Price (Limit):", 4, "", is_combo=False)
        self.price_entry = self._last_widget
        self.price_var = self._last_var
        self.price_entry.configure(state="disabled")

        self._build_input_row("Stop Price:", 5, "", is_combo=False)
        self.stop_entry = self._last_widget
        self.stop_var = self._last_var
        self.stop_entry.configure(state="disabled")

        # Execute Button
        self.execute_btn = ctk.CTkButton(self, text="EXECUTE ORDER", font=ctk.CTkFont(weight="bold"), fg_color="#2ecc71", hover_color="#27ae60", command=self.place_order)
        self.execute_btn.grid(row=2, column=0, padx=20, pady=(10, 20), sticky="ew")

        # Console Log
        self.console_label = ctk.CTkLabel(self, text="System Log", font=ctk.CTkFont(weight="bold"))
        self.console_label.grid(row=3, column=0, padx=20, sticky="w")
        
        self.console = ctk.CTkTextbox(self, height=150)
        self.console.grid(row=4, column=0, padx=20, pady=(0, 20), sticky="nsew")
        self.console.configure(state="disabled")

        # Network Initialization
        self.client = None
        self.log_to_console("Initializing connection...")
        
        # System Design: Initialize network connection in a background thread
        threading.Thread(target=self.init_client, daemon=True).start()

    def _build_input_row(self, label_text, row, default_value, is_combo=False, command=None):
        """Helper to build consistent UI rows."""
        label = ctk.CTkLabel(self.frame, text=label_text)
        label.grid(row=row, column=0, padx=(20, 10), pady=10, sticky="w")
        
        var = ctk.StringVar(value=default_value[0] if is_combo else default_value)
        if is_combo:
            widget = ctk.CTkOptionMenu(self.frame, values=default_value, variable=var, command=command)
        else:
            widget = ctk.CTkEntry(self.frame, textvariable=var)
            
        widget.grid(row=row, column=1, padx=(10, 20), pady=10, sticky="ew")
        self._last_var = var
        self._last_widget = widget

    def toggle_price_fields(self, choice):
        """Dynamic UI updating."""
        self.price_entry.configure(state="normal" if choice == "LIMIT" else "disabled")
        if choice != "LIMIT": self.price_var.set("")

        self.stop_entry.configure(state="normal" if choice == "STOP_MARKET" else "disabled")
        if choice != "STOP_MARKET": self.stop_var.set("")

    def log_to_console(self, message):
        """Thread-safe logging method."""
        def update():
            self.console.configure(state="normal")
            self.console.insert("end", message + "\n")
            self.console.see("end")
            self.console.configure(state="disabled")
        
        # System Design: Force UI updates onto the main GUI thread
        self.after(0, update)

    def init_client(self):
        try:
            self.client = get_binance_client()
            self.log_to_console("SUCCESS: Connected to Futures Testnet.")
        except Exception as e:
            self.log_to_console(f"CRITICAL: {str(e)}")
            self.after(0, lambda: self.execute_btn.configure(state="disabled", fg_color="gray"))

    def place_order(self):
        """
        System Design: Asynchronous Order Execution
        This function handles UI locking and spins up the worker thread.
        """
        # 1. Lock the button to prevent double-execution
        self.execute_btn.configure(state="disabled", text="PROCESSING...", fg_color="#f39c12", hover_color="#d68910")
        
        # 2. Gather Inputs
        symbol = self.symbol_var.get().strip()
        side = self.side_var.get()
        order_type = self.type_var.get()
        
        try:
            quantity = float(self.qty_var.get())
            price = float(self.price_var.get()) if self.price_var.get() else None
            stop_price = float(self.stop_var.get()) if self.stop_var.get() else None

            # 3. Validate Locally (Instant, no network lag)
            validate_inputs(symbol, side, order_type, quantity, price, stop_price)
            
            self.log_to_console("-" * 30)
            self.log_to_console(f"Dispatching {order_type} {side} for {quantity} {symbol}...")

            # 4. Spin up the Background Worker
            worker = threading.Thread(target=self._process_order_background, args=(symbol, side, order_type, quantity, price, stop_price))
            worker.daemon = True # Ensures thread dies if the main app is closed
            worker.start()

        except ValueError as ve:
            self.log_to_console(f"Validation Blocked: {str(ve)}")
            self.reset_button()

    def _process_order_background(self, symbol, side, order_type, quantity, price, stop_price):
        """This runs on a separate CPU thread, completely independent of the UI."""
        try:
            # Network Call
            response = execute_order(self.client, symbol, side, order_type, quantity, price, stop_price)
            
            # Success Handling
            self.log_to_console(f"SUCCESS | ID: {response.get('orderId')}")
            
        except Exception as e:
            # Error Handling
            self.log_to_console(f"REJECTED: {str(e)}")
            
        finally:
            # Always unlock the UI when finished, regardless of success/fail
            self.reset_button()

    def reset_button(self):
        """Thread-safe button reset."""
        def update():
            self.execute_btn.configure(state="normal", text="EXECUTE ORDER", fg_color="#2ecc71", hover_color="#27ae60")
        self.after(0, update)

if __name__ == "__main__":
    app = AdvancedTradingTerminal()
    app.mainloop()