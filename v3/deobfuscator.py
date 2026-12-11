import base64, urllib.parse, unicodedata, re, time

class UniversalDeobfuscator:
    B64_RE = re.compile(r"\b[A-Za-z0-9+/]{16,}={0,2}\b")

    def normalize_and_decode(self, text: str) -> dict:
        t0 = time.perf_counter()
        norm = unicodedata.normalize("NFKC", text or "")
        unquoted = urllib.parse.unquote(norm)
        decoded_chunks = []
        for m in self.B64_RE.findall(unquoted):
            try:
                raw = base64.b64decode(m + "==").decode("utf-8", errors="ignore")
                if len(raw.strip()) >= 6 and raw.isprintable():
                    decoded_chunks.append(raw.strip())
            except Exception:
                pass
        expanded = unquoted + (" | DECODED: " + " ; ".join(decoded_chunks) if decoded_chunks else "")
        lat = (time.perf_counter() - t0) * 1000
        return {"expanded_text": expanded, "hidden_payloads_found": len(decoded_chunks), "latency_ms": round(lat, 4)}
