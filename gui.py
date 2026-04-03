import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from bot.client import get_binance_client
from bot.validators import validate_inputs
from bot.orders import execute_order

class TradingBotGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Binance Futures Trading Bot")
        self.root.geometry("450x550")
        self.root.configure(padx=20, pady=20)

        # Title
        ttk.Label(root, text="Order Panel", font=("Helvetica", 16, "bold")).pack(pady=(0, 10))

        # Input Frame
        input_frame = ttk.Frame(root)
        input_frame.pack(fill="x", pady=10)

        # Symbol
        ttk.Label(input_frame, text="Symbol (e.g., BTCUSDT):").grid(row=0, column=0, sticky="w", pady=5)
        self.symbol_var = tk.StringVar(value="BTCUSDT")
        ttk.Entry(input_frame, textvariable=self.symbol_var).grid(row=0, column=1, sticky="ew", pady=5, padx=5)

        # Side
        ttk.Label(input_frame, text="Side:").grid(row=1, column=0, sticky="w", pady=5)
        self.side_var = tk.StringVar(value="BUY")
        ttk.Combobox(input_frame, textvariable=self.side_var, values=["BUY", "SELL"], state="readonly").grid(row=1, column=1, sticky="ew", pady=5, padx=5)

        # Order Type
        ttk.Label(input_frame, text="Order Type:").grid(row=2, column=0, sticky="w", pady=5)
        self.type_var = tk.StringVar(value="MARKET")
        self.type_combo = ttk.Combobox(input_frame, textvariable=self.type_var, values=["MARKET", "LIMIT", "STOP_MARKET"], state="readonly")
        self.type_combo.grid(row=2, column=1, sticky="ew", pady=5, padx=5)
        self.type_combo.bind("<<ComboboxSelected>>", self.toggle_price_fields)

        # Quantity
        ttk.Label(input_frame, text="Quantity:").grid(row=3, column=0, sticky="w", pady=5)
        self.qty_var = tk.StringVar(value="0.01")
        ttk.Entry(input_frame, textvariable=self.qty_var).grid(row=3, column=1, sticky="ew", pady=5, padx=5)

        # Price (For Limit)
        ttk.Label(input_frame, text="Price (Limit only):").grid(row=4, column=0, sticky="w", pady=5)
        self.price_var = tk.StringVar()
        self.price_entry = ttk.Entry(input_frame, textvariable=self.price_var, state="disabled")
        self.price_entry.grid(row=4, column=1, sticky="ew", pady=5, padx=5)

        # Stop Price (For Stop Market)
        ttk.Label(input_frame, text="Stop Price (Stop only):").grid(row=5, column=0, sticky="w", pady=5)
        self.stop_price_var = tk.StringVar()
        self.stop_entry = ttk.Entry(input_frame, textvariable=self.stop_price_var, state="disabled")
        self.stop_entry.grid(row=5, column=1, sticky="ew", pady=5, padx=5)

        # Execute Button
        self.execute_btn = ttk.Button(root, text="Execute Order", command=self.place_order)
        self.execute_btn.pack(fill="x", pady=10)

        # Console Output
        ttk.Label(root, text="Output Log:").pack(anchor="w")
        self.console = scrolledtext.ScrolledText(root, height=10, state="disabled", bg="#f0f0f0")
        self.console.pack(fill="both", expand=True)

        # Initialize Client
        self.client = None
        try:
            self.client = get_binance_client()
            self.log_to_console("System: Connected to Binance Testnet.\n")
        except Exception as e:
            self.log_to_console(f"System Error: {str(e)}\nCheck your .env file.\n")
            self.execute_btn.config(state="disabled")

    def toggle_price_fields(self, event=None):
        """Enable/Disable price fields dynamically based on order type."""
        order_type = self.type_var.get()
        
        self.price_entry.config(state="normal" if order_type == "LIMIT" else "disabled")
        if order_type != "LIMIT": self.price_var.set("")

        self.stop_entry.config(state="normal" if order_type == "STOP_MARKET" else "disabled")
        if order_type != "STOP_MARKET": self.stop_price_var.set("")

    def log_to_console(self, message):
        """Helper to write to the read-only text box."""
        self.console.config(state="normal")
        self.console.insert("end", message + "\n")
        self.console.see("end")
        self.console.config(state="disabled")

    def place_order(self):
        # 1. Gather raw inputs
        symbol = self.symbol_var.get().strip()
        side = self.side_var.get()
        order_type = self.type_var.get()
        
        try:
            # Safely parse floats
            quantity = float(self.qty_var.get())
            price = float(self.price_var.get()) if self.price_var.get() else None
            stop_price = float(self.stop_price_var.get()) if self.stop_price_var.get() else None

            # 2. Use our existing validator
            validate_inputs(symbol, side, order_type, quantity, price, stop_price)
            
            self.log_to_console(f"Attempting {order_type} {side} for {quantity} {symbol}...")
            
            # 3. Execute using our existing logic
            response = execute_order(self.client, symbol, side, order_type, quantity, price, stop_price)
            
            # 4. Success output
            self.log_to_console(f"SUCCESS! Order ID: {response.get('orderId')}")
            if response.get('avgPrice') and float(response.get('avgPrice')) > 0:
                self.log_to_console(f"Avg Price: {response.get('avgPrice')}")
            self.log_to_console("-" * 30)

        except ValueError as ve:
            messagebox.showwarning("Validation Error", str(ve))
            self.log_to_console(f"Error: {str(ve)}")
        except Exception as e:
            messagebox.showerror("Execution Error", "Failed to place order. Check logs.")
            self.log_to_console(f"API Error: {str(e)}")

if __name__ == "__main__":
    root = tk.Tk()
    app = TradingBotGUI(root)
    root.mainloop()
