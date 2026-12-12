import os
from v3.command_center import HTTPServer, Handler

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 7860))
    print(f"AETHER APEX v3.0 Cloud Platform listening on 0.0.0.0:{port}")
    HTTPServer(("0.0.0.0", port), Handler).serve_forever()
