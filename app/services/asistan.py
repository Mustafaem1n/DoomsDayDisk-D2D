"""Asistan yönlendirici — Aşama 2

Akış:
  1. Soruyu arama servisine sor.
  2. İlk sonuç HAYATİ bir kartsa (ilk yardım, ilaç, mantar, bitki): yalnızca o kartı aç.
     Dil modeli ASLA kendi cümlesini kurmaz.  (İlke 4, Risk R5)
  3. Arama skoru eşiğin (LLM_ESIK) üstündeyse: kartı aç.
  4. Değilse: llama.cpp'ye sor (bağlam = ilk 3 arama sonucu). Rehberde yoksa Wikipedia'ya bak.
  5. "en yakın hastane", "X'e nasıl giderim" gibi niyetler → harita / rota servisine yönlendir.

Ölçüm için üç yöntem bir parametreyle seçilebilir olmalı:
  POST /api/asistan  {"soru": "...", "yontem": "arama" | "llm" | "hibrit"}
  -> {"cevap", "kart_id", "kaynak", "sure_ms"}

Modeller: data/modeller/*.gguf (1–4 milyar parametre, Qwen / Gemma sınıfı)
Ölçüm: eval/olcum.py
"""
