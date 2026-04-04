import time
from bot.client import get_binance_client

def run_benchmark():
    try:
        client = get_binance_client()
        print("Initiating Latency Benchmark Test...")
        print("-" * 30)
        
        times = []
        for i in range(1, 11):
            start = time.perf_counter()
            client.futures_ping()  # Safely pings the Binance server
            end = time.perf_counter()
            
            elapsed_ms = (end - start) * 1000
            times.append(elapsed_ms)
            print(f"Request {i}/10: {elapsed_ms:.2f} ms")
            
        avg_latency = sum(times) / len(times)
        best_latency = min(times)
        
        print("-" * 30)
        print("🚀 BENCHMARK RESULTS 🚀")
        print(f"Average Latency: {avg_latency:.2f} ms")
        print(f"Peak Speed:      {best_latency:.2f} ms")
        
    except Exception as e:
        print(f"Error during benchmark: {str(e)}")

if __name__ == "__main__":
    run_benchmark()
