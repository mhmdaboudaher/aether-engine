from v3.command_center import HTTPServer, Handler
import webbrowser, threading

if __name__ == "__main__":
    url = "http://127.0.0.1:8090"
    print(f"Launching AETHER APEX v3.0 Command Center at {url}")
    threading.Timer(1.0, lambda: webbrowser.open(url)).start()
    HTTPServer(("127.0.0.1", 8090), Handler).serve_forever()
